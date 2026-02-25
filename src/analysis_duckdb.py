# Regional KPI summary via DuckDB — runs SQL directly against the CSV
# without loading into pandas first. Lightweight, no server required.

import duckdb


def regional_summary(csv_path="../data/synthetic_tickets.csv"):
    """Return a DataFrame of breach rate and aging KPIs grouped by region."""
    con = duckdb.connect()  # in-process database, no external server
    return con.execute(f"""
        SELECT
            region,
            COUNT(*) AS total_tickets,
            SUM(sla_breach) AS breaches,
            ROUND(100.0 * SUM(sla_breach) / COUNT(*), 2) AS breach_rate_pct,
            ROUND(AVG(aging_days), 2) AS avg_aging_days
        FROM read_csv_auto('{csv_path}')
        GROUP BY region
        ORDER BY breach_rate_pct DESC
    """).fetchdf()


if __name__ == "__main__":
    print(regional_summary().to_string(index=False))

