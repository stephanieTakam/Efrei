with connection.transaction():
    connection.execute("""
        UPDATE velo
        SET etat = 'en_trajet',
            station_id = NULL
        WHERE id = 1
          AND station_id = 5;
    """)

    connection.execute("""
        INSERT INTO trajet (
            abonne_id,
            velo_id,
            station_depart_id,
            depart_le
        )
        VALUES (
            42,
            1,
            5,
            CURRENT_TIMESTAMP
        );
    """)