CREATE TABLE IF NOT EXISTS orders (
    id      TEXT PRIMARY KEY,
    sender  TEXT NOT NULL,
    status  TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS order_items (
    order_id  TEXT    NOT NULL REFERENCES orders(id),
    position  INTEGER NOT NULL,
    name      TEXT    NOT NULL,
    quantity  INTEGER NOT NULL,
    PRIMARY KEY (order_id, position)
);
