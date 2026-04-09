<?php
require_once 'config/db.php';

// Fetch stats
$totalStudents = $pdo->query("SELECT COUNT(*) FROM students")->fetchColumn();
$totalViolations = $pdo->query("SELECT COUNT(*) FROM violations WHERE DATE(violation_time) = CURDATE()")->fetchColumn();
$recentViolations = $pdo->query("
    SELECT v.*, s.name, s.focus_score 
    FROM violations v 
    JOIN students s ON v.student_reg_no = s.reg_no 
    ORDER BY v.violation_time DESC 
    LIMIT 10
")->fetchAll(PDO::FETCH_ASSOC);
?>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AI Classroom Monitor - Dashboard</title>
    <!-- Add Boxicons for icons -->
    <link href='https://unpkg.com/boxicons@2.1.4/css/boxicons.min.css' rel='stylesheet'>
    <link rel="stylesheet" href="css/style.css">
</head>
<body>
    <div class="bg-glow"></div>
    <div class="bg-glow-2"></div>

    <aside class="sidebar">
        <a href="index.php" class="logo">
            <i class='bx bx-scan'></i>
            <span>EduMonitor AI</span>
        </a>
        <ul class="nav-links">
            <li><a href="index.php" class="nav-link active"><i class='bx bx-grid-alt'></i> Dashboard</a></li>
            <li><a href="students.php" class="nav-link"><i class='bx bx-user'></i> Students Risk</a></li>
            <li><a href="#" class="nav-link"><i class='bx bx-history'></i> Reports</a></li>
            <li><a href="#" class="nav-link"><i class='bx bx-cog'></i> Settings</a></li>
        </ul>
    </aside>

    <main class="main-content">
        <header class="header animate-fade">
            <h1>Live Surveillance Dashboard</h1>
            <div class="user-profile">
                <span style="color: var(--text-muted);">Admin Portal</span>
                <div class="avatar">A</div>
            </div>
        </header>

        <section class="stats-grid animate-fade delay-1">
            <div class="stat-card">
                <div class="stat-icon primary"><i class='bx bx-group'></i></div>
                <div class="stat-details">
                    <h3>Active Students</h3>
                    <p><?= htmlspecialchars($totalStudents) ?></p>
                </div>
            </div>
            <div class="stat-card">
                <div class="stat-icon danger"><i class='bx bx-error-circle'></i></div>
                <div class="stat-details">
                    <h3>Violations Today</h3>
                    <p><?= htmlspecialchars($totalViolations) ?></p>
                </div>
            </div>
            <div class="stat-card">
                <div class="stat-icon success"><i class='bx bx-check-shield'></i></div>
                <div class="stat-details">
                    <h3>System Status</h3>
                    <p>Online</p>
                </div>
            </div>
        </section>

        <section class="table-container animate-fade delay-2">
            <div class="table-header">
                <h2>Real-Time Alert Feed</h2>
                <button class="pill" style="background: var(--primary); color: white; border: none; cursor: pointer; padding: 0.5rem 1rem;">
                    <i class='bx bx-refresh'></i> Refresh Logs
                </button>
            </div>
            <table>
                <thead>
                    <tr>
                        <th>Evidence</th>
                        <th>Student Name</th>
                        <th>Reg No</th>
                        <th>Time</th>
                        <th>Violation Type</th>
                        <th>Focus Score</th>
                    </tr>
                </thead>
                <tbody>
                    <?php if (count($recentViolations) > 0): ?>
                        <?php foreach($current = $recentViolations as $violation): ?>
                        <tr>
                            <td>
                                <!-- Append unique query to bypass cache -->
                                <img src="<?= htmlspecialchars($violation['image_path']) ?>?v=<?= time() ?>" alt="Evidence" class="img-thumb" onerror="this.src='https://via.placeholder.com/60x40?text=No+Img'">
                            </td>
                            <td style="font-weight: 500;"><?= htmlspecialchars($violation['name']) ?></td>
                            <td><span style="color: var(--text-muted);"><?= htmlspecialchars($violation['student_reg_no']) ?></span></td>
                            <td><?= date('h:i A, M d', strtotime($violation['violation_time'])) ?></td>
                            <td>
                                <span class="pill danger">
                                    <i class='bx bx-mobile'></i>
                                    <?= htmlspecialchars(str_replace('_', ' ', $violation['type'])) ?>
                                </span>
                            </td>
                            <td>
                                <?php 
                                $score = floatval($violation['focus_score']);
                                $pillClass = 'success';
                                if($score < 50) $pillClass = 'danger';
                                elseif($score < 80) $pillClass = 'warning';
                                ?>
                                <span class="pill <?= $pillClass ?>"><?= number_format($score, 1) ?>%</span>
                            </td>
                        </tr>
                        <?php endforeach; ?>
                    <?php else: ?>
                        <tr>
                            <td colspan="6" style="text-align: center; color: var(--text-muted); padding: 2rem;">No violations detected today. Classroom is focused.</td>
                        </tr>
                    <?php endif; ?>
                </tbody>
            </table>
        </section>
    </main>
</body>
</html>
