-- Demo data for runtime manual acceptance.
INSERT IGNORE INTO sys_user
  (id, username, password_hash, real_name, nickname, phone, email, gender, user_role, user_status, is_deleted)
VALUES
  (900001, 'demo_customer', 'demo-password-hash', 'Demo Customer', 'Customer', '13900000001', 'customer@example.com', 0, 1, 1, 0),
  (900002, 'demo_merchant', 'demo-password-hash', 'Demo Merchant', 'Merchant', '13900000002', 'merchant@example.com', 0, 2, 1, 0);

INSERT IGNORE INTO user_address
  (id, user_id, receiver_name, receiver_phone, province, city, district, detail_address, is_default, address_tag, is_deleted)
VALUES
  (900001, 900001, 'Demo Customer', '13900000001', 'Guangdong', 'Guangzhou', 'Tianhe', 'Demo Road 1', 1, 'Home', 0);

INSERT IGNORE INTO shop
  (id, owner_user_id, shop_name, shop_notice, contact_phone, province, city, district, detail_address,
   longitude, latitude, business_start_time, business_end_time, minimum_order_amount, delivery_fee,
   average_score, monthly_sales, shop_status, is_deleted)
VALUES
  (900001, 900002, 'Demo Noodle Shop', 'Open for demo orders', '13900000002', 'Guangdong', 'Guangzhou',
   'Tianhe', 'Demo Food Street 88', 113.330000, 23.130000, '09:00:00', '22:00:00',
   0.00, 3.00, 4.80, 128, 1, 0);

INSERT IGNORE INTO dish_category
  (id, shop_id, category_name, sort_order, category_status, is_deleted)
VALUES
  (900001, 900001, 'Staple Food', 1, 1, 0);

INSERT IGNORE INTO dish
  (id, shop_id, category_id, dish_name, dish_description, price, original_price, stock_quantity,
   sales_count, packing_fee, taste_tag, sort_order, dish_status, is_deleted)
VALUES
  (900001, 900001, 900001, 'Demo Beef Noodles', 'Seeded dish for CRUD and checkout demo',
   18.00, 20.00, 99, 32, 1.00, 'hot', 1, 1, 0);

INSERT IGNORE INTO shopping_cart
  (id, user_id, shop_id, dish_id, quantity, selected, remark, is_deleted)
VALUES
  (900001, 900001, 900001, 900001, 2, 1, 'demo checkout item', 0);

INSERT IGNORE INTO order_info
  (id, order_no, user_id, shop_id, address_id, receiver_name, receiver_phone, receiver_address,
   order_status, pay_status, delivery_type, dish_amount, packing_amount, delivery_fee,
   discount_amount, total_amount, paid_amount, is_deleted)
VALUES
  (900001, 'DEMO202606100001', 900001, 900001, 900001, 'Demo Customer', '13900000001',
   'Guangdong Guangzhou Tianhe Demo Road 1', 20, 1, 1, 36.00, 2.00, 3.00, 0.00, 41.00, 41.00, 0);
