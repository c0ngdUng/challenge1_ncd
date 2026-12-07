<?php

declare(strict_types=1);

$user = current_user();
switch ($page) {
    case 'dashboard':
        $counts = [];
        foreach (['users', 'assignments', 'challenges'] as $table) {
            $counts[$table] = (int) query("SELECT COUNT(*) FROM $table")->fetchColumn();
        }
        $latest = query('SELECT a.*, u.full_name AS teacher_name FROM assignments a JOIN users u ON u.id = a.teacher_id ORDER BY a.created_at DESC, a.id DESC LIMIT 4')->fetchAll();
        $newChallenges = query('SELECT id, title, hint FROM challenges ORDER BY id DESC LIMIT 2')->fetchAll();
        break;
    case 'users':
        $search = is_string($_GET['q'] ?? '') ? trim($_GET['q'] ?? '') : '';
        $search = mb_substr($search, 0, 100);
        $members = query('SELECT id, username, full_name, email, phone, role FROM users WHERE full_name LIKE ? OR username LIKE ? ORDER BY role, full_name', ['%'.$search.'%', '%'.$search.'%'])->fetchAll();
        break;
    case 'user':
        $member = fetch_or_404('users', id_param());
        // Password hash never goes to the view.
        unset($member['password_hash']);
        $messages = query('SELECT m.*, u.full_name AS sender_name FROM messages m JOIN users u ON u.id = m.sender_id WHERE m.recipient_id = ? ORDER BY m.created_at DESC, m.id DESC', [$member['id']])->fetchAll();
        break;
    case 'student-form':
        $student = isset($_GET['id']) ? fetch_or_404('users', id_param()) : null;
        if ($student && $student['role'] !== 'student') {
            abort_request(403, 'Chỉ quản lý tài khoản sinh viên.');
        }
        break;
    case 'message-edit':
        $message = fetch_or_404('messages', id_param());
        if ((int) $message['sender_id'] !== (int) $user['id']) {
            abort_request(403, 'Bạn chỉ có thể sửa tin nhắn do mình gửi.');
        }
        break;
    case 'assignments':
        $assignments = query('SELECT a.*, u.full_name AS teacher_name FROM assignments a JOIN users u ON u.id = a.teacher_id ORDER BY a.created_at DESC, a.id DESC')->fetchAll();
        break;
    case 'assignment':
        $assignment = fetch_or_404('assignments', id_param());
        $teacherName = query('SELECT full_name FROM users WHERE id = ?', [$assignment['teacher_id']])->fetchColumn();
        $ownSubmission = $user['role'] === 'student' ? query('SELECT original_name, submitted_at FROM submissions WHERE assignment_id = ? AND student_id = ?', [$assignment['id'], $user['id']])->fetch() : null;
        $submissionCount = $user['role'] === 'teacher' ? (int) query('SELECT COUNT(*) FROM submissions WHERE assignment_id = ?', [$assignment['id']])->fetchColumn() : null;
        break;
    case 'submissions':
        $assignment = fetch_or_404('assignments', id_param());
        $submissions = query('SELECT s.*, u.full_name, u.username FROM submissions s JOIN users u ON u.id = s.student_id WHERE s.assignment_id = ? ORDER BY s.submitted_at DESC', [$assignment['id']])->fetchAll();
        break;
    case 'challenges':
        $challenges = query('SELECT c.id, c.title, c.hint, c.created_at, u.full_name AS teacher_name FROM challenges c JOIN users u ON u.id = c.teacher_id ORDER BY c.id DESC')->fetchAll();
        break;
    case 'challenge':
        $challenge = $solved['challenge'] ?? fetch_or_404('challenges', id_param());
        break;
}
