-- Chỉ sử dụng cho database CI mới được tạo, không chạy trên database của người dùng.
SET NOCOUNT ON;
IF DB_NAME() <> N'SeafoodStoreAC2CI' THROW 50000, 'Sai database CI', 1;
IF EXISTS (SELECT 1 FROM dbo.products) THROW 50001, 'Database CI phải trống', 1;
INSERT INTO dbo.products (name, type, origin, unit, price, quantity, description, image_url, status)
VALUES
(N'Tôm sú Cà Mau',N'Tom',N'Cà Mau',N'kg',280000,10,N'',N'',1),
(N'Tôm hùm Alaska',N'Tom',N'Canada',N'kg',1200000,10,N'',N'',1),
(N'Cua gạch Cà Mau',N'Cua',N'Cà Mau',N'kg',520000,10,N'',N'',1),
(N'Ghẹ xanh Phú Quốc',N'Cua',N'Phú Quốc',N'kg',390000,10,N'',N'',1),
(N'Mực ống Nha Trang',N'Muc',N'Nha Trang',N'kg',220000,10,N'',N'',1),
(N'Cá hồi phi lê',N'Ca',N'Na Uy',N'kg',380000,10,N'',N'',1),
(N'Nghêu Bến Tre',N'HaiSan',N'Bến Tre',N'kg',75000,10,N'',N'',1),
(N'Ốc hương',N'HaiSan',N'Khánh Hòa',N'kg',360000,10,N'',N'',1),
(N'QA_261206a Tôm sú hết hàng',N'Tom',N'Cà Mau',N'kg',280000,0,N'',N'',1),
(N'QA_261206a Tôm sú ngừng bán',N'Tom',N'Cà Mau',N'kg',280000,10,N'',N'',0);
