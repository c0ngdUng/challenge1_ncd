<section class="page-heading"><div><span class="eyebrow">GÓC CÁ NHÂN</span><h1>Hồ sơ của tôi</h1><p>Cập nhật thông tin liên hệ để luôn kết nối với lớp.</p></div></section>
<form class="panel form-stack form-panel" method="post" action="<?= e(url('profile')) ?>"><?= csrf_field() ?><input type="hidden" name="action" value="profile_save">
    <div class="form-grid"><label>Tên đăng nhập<input value="<?= e($user['username']) ?>" disabled><small>Tên đăng nhập do giáo viên quản lý.</small></label><label>Họ và tên<input value="<?= e($user['full_name']) ?>" disabled><small>Họ tên do giáo viên quản lý.</small></label><label>Email<input name="email" type="email" value="<?= e($user['email']) ?>" maxlength="190" required></label><label>Số điện thoại<input name="phone" type="tel" value="<?= e($user['phone']) ?>" pattern="\+?[0-9]{9,15}" maxlength="16" required></label></div>
    <hr><h2>Đổi mật khẩu</h2><p class="muted">Để trống nếu bạn chỉ muốn cập nhật thông tin liên hệ.</p>
    <div class="form-grid"><label>Mật khẩu hiện tại<input type="password" name="current_password" autocomplete="current-password" maxlength="72"></label><label>Mật khẩu mới<input type="password" name="password" autocomplete="new-password" minlength="8" maxlength="72"><small>8–72 byte, đủ chữ hoa, thường, số và ký tự đặc biệt.</small></label></div>
    <button class="button" type="submit">Lưu thay đổi</button>
</form>
