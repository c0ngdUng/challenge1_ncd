<div class="auth-grid">
    <section class="auth-story">
        <a class="brand light" href="<?= e(url('login')) ?>"><span class="brand-mark">L</span><span>Lớp Mình</span></a>
        <span class="eyebrow light-text">KHÔNG GIAN CỦA CHÚNG TA</span>
        <h1>Học cùng nhau.<br>Đi xa hơn.</h1>
        <p>Kết nối với lớp, tìm tài liệu và hoàn thành những thử thách mới — tất cả ở một nơi.</p>
        <div class="study-art" aria-hidden="true"><div class="art-orbit"></div><div class="art-card card-back"><span>✧</span><strong>Một ý tưởng mới</strong><small>bắt đầu từ sự tò mò.</small></div><div class="art-card card-front"><span class="book-lines">▤</span><strong>Hôm nay bạn học gì?</strong><div class="art-line"></div><div class="art-line short"></div><span class="art-check">✓ Sẵn sàng khám phá</span></div></div>
        <span class="auth-credit">Dành cho một lớp học. Mở ra nhiều khả năng.</span>
    </section>
    <section class="auth-form-panel">
        <div class="auth-form-wrap"><span class="eyebrow">CHÀO MỪNG TRỞ LẠI</span><h2>Đăng nhập lớp học</h2><p class="muted">Dùng tài khoản được giáo viên cung cấp.</p>
            <form method="post" action="<?= e(url('login')) ?>" class="form-stack">
                <?= csrf_field() ?><input type="hidden" name="action" value="login">
                <label>Tên đăng nhập<input name="username" autocomplete="username" placeholder="Nhập tên đăng nhập" maxlength="50" required autofocus></label>
                <label>Mật khẩu<input type="password" name="password" autocomplete="current-password" placeholder="Nhập mật khẩu" maxlength="72" required></label>
                <button class="button full" type="submit">Đăng nhập</button>
            </form>
            <p class="auth-help">Cần tài khoản hoặc quên mật khẩu?<br>Hãy liên hệ giáo viên của lớp.</p>
        </div>
        <span class="auth-bottom">Challenge 1 · NguyenCongDung</span>
    </section>
</div>
