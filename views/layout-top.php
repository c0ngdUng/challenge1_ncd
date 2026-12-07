<!doctype html>
<html lang="vi">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <meta name="description" content="Không gian học tập của lớp: thành viên, tài liệu, bài tập và những câu đố thú vị.">
    <title><?= e($title) ?> · <?= e(config('app_name')) ?></title>
    <link rel="icon" href="<?= e(asset('favicon.svg')) ?>" type="image/svg+xml">
    <link rel="stylesheet" href="<?= e(asset('app.css')) ?>">
    <script src="<?= e(asset('app.js')) ?>" defer></script>
</head>
<body class="<?= current_user() ? 'app-body' : 'auth-body' ?>">
<a class="skip-link" href="#main">Đến nội dung chính</a>
<?php if ($navUser = current_user()) { ?>
<aside class="sidebar" aria-label="Điều hướng chính">
    <a class="brand" href="<?= e(url()) ?>"><span class="brand-mark">L</span><span>Lớp Mình<span class="brand-caption">Cùng học. Cùng tiến bộ.</span></span></a>
    <div class="class-label">KHÔNG GIAN LỚP HỌC</div>
    <nav>
        <?php foreach (['dashboard' => ['◈', 'Tổng quan'], 'users' => ['♧', 'Thành viên'], 'assignments' => ['▤', 'Bài tập'], 'challenges' => ['✧', 'Giải đố']] as $navPage => [$symbol, $label]) { ?>
            <?php $active = ($page ?? '') === $navPage || ($navPage === 'users' && in_array($page ?? '', ['user', 'student-form', 'message-edit'])) || ($navPage === 'assignments' && in_array($page ?? '', ['assignment', 'assignment-new', 'submissions'])) || ($navPage === 'challenges' && in_array($page ?? '', ['challenge', 'challenge-new'])); ?>
            <a class="nav-link <?= $active ? 'active' : '' ?>" <?= $active ? 'aria-current="page"' : '' ?> href="<?= e(url($navPage)) ?>"><span aria-hidden="true"><?= $symbol ?></span><?= $label ?></a>
        <?php } ?>
    </nav>
    <div class="sidebar-note"><span class="note-star" aria-hidden="true">✦</span><strong>Mỗi ngày một điều mới</strong><p>Một bài tập nhỏ hôm nay.<br>Một bước tiến dài ngày mai.</p></div>
    <div class="sidebar-user">
        <a class="user-mini" href="<?= e(url('profile')) ?>"><span class="avatar small"><?= e(initials($navUser['full_name'])) ?></span><span><strong><?= e($navUser['full_name']) ?></strong><small><?= $navUser['role'] === 'teacher' ? 'Giáo viên' : 'Sinh viên' ?></small></span></a>
        <form method="post" action="<?= e(url()) ?>"><?= csrf_field() ?><input type="hidden" name="action" value="logout"><button class="logout" type="submit">Đăng xuất</button></form>
    </div>
</aside>
<div class="workspace">
    <header class="topbar"><span>Không gian lớp học <span class="topbar-slash">/</span> <strong><?= e($title) ?></strong></span><a class="profile-link" href="<?= e(url('profile')) ?>">Hồ sơ của tôi <span class="avatar tiny"><?= e(initials($navUser['full_name'])) ?></span></a></header>
<?php } ?>
<main id="main" class="<?= current_user() ? 'main-content' : 'auth-main' ?>">
<?php foreach ($_SESSION['flash'] ?? [] as $notice) { ?>
    <div class="alert <?= e($notice['type']) ?>" role="status"><?= e($notice['message']) ?></div>
<?php } unset($_SESSION['flash']); ?>
