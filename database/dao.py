from database.DB_connect import DBConnect
from model.magazzino import Magazzino
from model.rotta import Rotta

class DAO:
    @staticmethod
    def get_all_magazzini(year):
        """
        Restituisce il dizionario di tutti i magazzini collegati da almeno una rotta fino all'anno specificato.
        year: anno massimo da considerare
        """
        conn = DBConnect.get_connection()
        magazzini = {}

        cursor = conn.cursor(dictionary=True)
        query = """
                SELECT DISTINCT m.id, m.nome, m.citta, m.superficie, m.capienza, m.attivo
                FROM magazzino m, rotta r
                WHERE r.anno <= %s and (m.id = r.id_magazzino1 or m.id = r.id_magazzino2)
                ORDER BY m.nome
                """
        cursor.execute(query, (year,))

        for row in cursor:
            if magazzini.get(row['id']) is None:
                magazzini[row["id"]] = Magazzino(**row)

        cursor.close()
        conn.close()
        return magazzini

    @staticmethod
    def get_rotte(magazzini, year):
        """
        Restituisce tutte le rotte tra magazzini fino all'anno specificato.
        :param: magazzini: dizionario {magazzino_id: Magazzino} per associare gli oggetti ai loro id.
        :param: year: anno massimo da considerare
        """
        conn = DBConnect.get_connection()
        rotte = {}

        cursor = conn.cursor(dictionary=True)
        query = """
                SELECT id_magazzino1, id_magazzino2, distanza, tipo_strada, durata
                FROM rotta
                WHERE anno <= %s
                """
        cursor.execute(query, (year,))

        for row in cursor:
            m1 = magazzini.get(row["id_magazzino1"])
            m2 = magazzini.get(row["id_magazzino2"])

            if m1 is not None and m2 is not None and (m1, m2) not in rotte:
                rotte[m1, m2] = Rotta(m1, m2, row["distanza"], row["tipo_strada"], row["durata"])

        cursor.close()
        conn.close()
        return rotte