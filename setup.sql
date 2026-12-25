-- MySQL 8.0: open in MySQL Workbench and run the whole file (lightning icon).
CREATE DATABASE IF NOT EXISTS vendor_audit;
USE vendor_audit;

CREATE TABLE IF NOT EXISTS incidents (
    vendor       VARCHAR(50)  NOT NULL,
    incident_id  VARCHAR(100) NOT NULL,
    title        VARCHAR(500),
    impact       VARCHAR(30),
    status       VARCHAR(30),
    started_at   DATETIME     NOT NULL,   -- UTC
    resolved_at  DATETIME     NULL,       -- UTC, empty while open
    last_checked TIMESTAMP    DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (vendor, incident_id)
);

-- One clean table for Power BI.
-- in_common_window = 1 means the period that all vendors have data for.
CREATE OR REPLACE VIEW incident_report AS
WITH first_seen AS (
    SELECT vendor, MIN(started_at) AS first_at FROM incidents GROUP BY vendor
),
common_window AS (
    SELECT MAX(first_at) AS window_start FROM first_seen
)
SELECT i.vendor, i.incident_id, i.title, i.impact, i.status,
       i.started_at,
       DATE(i.started_at) AS incident_date,
       i.resolved_at,
       TIMESTAMPDIFF(MINUTE, i.started_at, i.resolved_at) / 60.0 AS hours_to_resolve,
       CASE WHEN i.started_at >= w.window_start THEN 1 ELSE 0 END AS in_common_window
FROM incidents i CROSS JOIN common_window w;
