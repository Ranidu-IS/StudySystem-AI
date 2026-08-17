def get_degree_domain_weights(
    connection,
    degree_id
):
    """
    Load project-domain relevance scores
    for the selected degree from PostgreSQL.

    Returns:
        {
            "Data Analytics": 90.0,
            "Cyber Security": 55.0,
            ...
        }
    """

    cursor = connection.cursor()

    try:
        query = """
            SELECT
                pd.name,
                ddw.relevance_score
            FROM degree_domain_weights ddw
            JOIN project_domains pd
                ON ddw.domain_id = pd.id
            WHERE ddw.degree_id = %s
            ORDER BY pd.name;
        """

        cursor.execute(
            query,
            (degree_id,)
        )

        rows = cursor.fetchall()

        if not rows:
            raise ValueError(
                f"No domain weights found for degree_id={degree_id}"
            )

        return {
            row[0]: float(row[1])
            for row in rows
        }

    finally:
        cursor.close()