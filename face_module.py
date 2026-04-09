import cv2
import face_recognition
import os
import numpy as np

class FaceIdentifier:
    def __init__(self, dataset_path='dataset'):
        self.dataset_path = dataset_path
        self.known_face_encodings = []
        self.known_face_names = []
        self._load_dataset()

    def _load_dataset(self):
        """
        Loads images from the dataset folder.
        The filename format should be: REG001.jpg, REG002.png etc.
        """
        if not os.path.exists(self.dataset_path):
            os.makedirs(self.dataset_path)
            print(f"Created dataset folder at {self.dataset_path}. Please add named images.")
            return

        print("Loading known faces...")
        for filename in os.listdir(self.dataset_path):
            if filename.endswith(('.jpg', '.jpeg', '.png')):
                filepath = os.path.join(self.dataset_path, filename)
                # The name is the reg_no (e.g., REG001)
                name = os.path.splitext(filename)[0]
                
                image = face_recognition.load_image_file(filepath)
                encodings = face_recognition.face_encodings(image)
                if len(encodings) > 0:
                    self.known_face_encodings.append(encodings[0])
                    self.known_face_names.append(name)
        print(f"Loaded {len(self.known_face_names)} faces.")

    def identify(self, frame):
        """
        Identifies faces in the frame.
        Returns a list of dicts: [{'name': reg_no, 'box': [top, right, bottom, left]}]
        """
        # Resize frame for faster processing
        small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
        # Convert BGR to RGB
        rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

        # Find all faces and encodings in the current frame
        face_locations = face_recognition.face_locations(rgb_small_frame)
        face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)

        face_identities = []
        for (top, right, bottom, left), face_encoding in zip(face_locations, face_encodings):
            name = "Unknown"
            
            if self.known_face_encodings:
                # See if the face is a match
                matches = face_recognition.compare_faces(self.known_face_encodings, face_encoding)
                face_distances = face_recognition.face_distance(self.known_face_encodings, face_encoding)
                
                best_match_index = np.argmin(face_distances)
                if matches[best_match_index]:
                    name = self.known_face_names[best_match_index]

            # Scale back up face locations since the frame we detected in was scaled to 1/4 size
            face_identities.append({
                'name': name,
                'box': [top * 4, right * 4, bottom * 4, left * 4]
            })

        return face_identities
