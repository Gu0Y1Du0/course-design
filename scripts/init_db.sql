-- init_db.sql — PostgreSQL 数据库初始化
-- 通过 docker-compose 的 docker-entrypoint-initdb.d 自动执行

-- 创建数据库（如果 docker compose 没有自动创建）
-- CREATE DATABASE ecommerce_realtime;

\c ecommerce_realtime;

-- ============================================
-- 基础指标表（对应原 MySQL 表）
-- ============================================

-- 每日访问量
CREATE TABLE IF NOT EXISTS visitcount_everyday (
    id SERIAL PRIMARY KEY,
    datetime VARCHAR(20) NOT NULL,
    visitcount DOUBLE PRECISION NOT NULL
);

-- 每日销售额
CREATE TABLE IF NOT EXISTS salevolume (
    id SERIAL PRIMARY KEY,
    datetime VARCHAR(20) NOT NULL,
    salevolume DOUBLE PRECISION NOT NULL
);

-- 每门店每日销售额
CREATE TABLE IF NOT EXISTS store_sale (
    id SERIAL PRIMARY KEY,
    datetime VARCHAR(20) NOT NULL,
    store_id VARCHAR(20) NOT NULL,
    sale DOUBLE PRECISION NOT NULL
);

-- ============================================
-- 扩展指标表
-- ============================================

-- 行为类型统计 (E1)
CREATE TABLE IF NOT EXISTS behavior_stats (
    id SERIAL PRIMARY KEY,
    datetime VARCHAR(20) NOT NULL,
    behavior_type VARCHAR(10) NOT NULL,
    count INTEGER NOT NULL
);

-- 商品销量 Top10 (E4/B4 共用)
CREATE TABLE IF NOT EXISTS goods_ranking (
    id SERIAL PRIMARY KEY,
    datetime VARCHAR(20) NOT NULL,
    goods_no VARCHAR(20) NOT NULL,
    sale_count INTEGER NOT NULL
);

-- 商品销售额 Top10 (E3)
CREATE TABLE IF NOT EXISTS goods_sale_ranking (
    id SERIAL PRIMARY KEY,
    datetime VARCHAR(20) NOT NULL,
    goods_no VARCHAR(20) NOT NULL,
    total_sale DOUBLE PRECISION NOT NULL
);

-- 门店访问量 Top10 (E5)
CREATE TABLE IF NOT EXISTS store_visit_ranking (
    id SERIAL PRIMARY KEY,
    datetime VARCHAR(20) NOT NULL,
    store_id VARCHAR(20) NOT NULL,
    visit_count INTEGER NOT NULL
);

-- 门店销售额 Top10 (E6)
CREATE TABLE IF NOT EXISTS store_sale_ranking (
    id SERIAL PRIMARY KEY,
    datetime VARCHAR(20) NOT NULL,
    store_id VARCHAR(20) NOT NULL,
    total_sale DOUBLE PRECISION NOT NULL
);

-- 转化率 (E7-E9)
CREATE TABLE IF NOT EXISTS conversion_rates (
    id SERIAL PRIMARY KEY,
    datetime VARCHAR(20) NOT NULL,
    purchase_rate DOUBLE PRECISION NOT NULL DEFAULT 0,
    cart_rate DOUBLE PRECISION NOT NULL DEFAULT 0,
    fav_rate DOUBLE PRECISION NOT NULL DEFAULT 0
);

-- 客单价 (E10)
CREATE TABLE IF NOT EXISTS avg_order_value (
    id SERIAL PRIMARY KEY,
    datetime VARCHAR(20) NOT NULL,
    avg_value DOUBLE PRECISION NOT NULL
);

-- ============================================
-- 索引
-- ============================================
CREATE INDEX IF NOT EXISTS idx_visitcount_datetime ON visitcount_everyday(datetime);
CREATE INDEX IF NOT EXISTS idx_salevolume_datetime ON salevolume(datetime);
CREATE INDEX IF NOT EXISTS idx_store_sale_datetime ON store_sale(datetime);
CREATE INDEX IF NOT EXISTS idx_behavior_stats_datetime ON behavior_stats(datetime);
