-- Four demo accounts; import AFTER schema.sql.
SET NAMES utf8mb4;

INSERT INTO users (`id`, `username`, `password_hash`, `full_name`, `email`, `phone`, `role`, `created_at`) VALUES ('1', 'teacher1', '$2y$12$OPCwJxZNdS/Jvt7YAmKnM.4TEDDavcZJKSc.34OJsrCmBRmRCmF6O', 'Nguyễn Minh Anh', 'teacher1@example.com', '0901000001', 'teacher', '2026-12-07 11:03:38');
INSERT INTO users (`id`, `username`, `password_hash`, `full_name`, `email`, `phone`, `role`, `created_at`) VALUES ('2', 'teacher2', '$2y$12$faeuD885mYBNSwVJYQBPzu0fOYfnA76YotTP1WM9XyyK7vK3bw81S', 'Trần Hoàng Nam', 'teacher2@example.com', '0901000002', 'teacher', '2026-12-07 11:03:38');
INSERT INTO users (`id`, `username`, `password_hash`, `full_name`, `email`, `phone`, `role`, `created_at`) VALUES ('3', 'student1', '$2y$12$Ej5N..KYtlq0d7j7RNfSiuqPNNEtHRsUwIgGCIJIzpSlWAlQvPLi6', 'Lê Phương Linh', 'student1@example.com', '0902000001', 'student', '2026-12-07 11:03:38');
INSERT INTO users (`id`, `username`, `password_hash`, `full_name`, `email`, `phone`, `role`, `created_at`) VALUES ('4', 'student2', '$2y$12$Ur4aq6z1fflNpzausVIV2OZEX6z6O.oUdFPx58Pv4ICj.kSnu8JEC', 'Phạm Đức Huy', 'student2@example.com', '0902000002', 'student', '2026-12-07 11:03:38');
