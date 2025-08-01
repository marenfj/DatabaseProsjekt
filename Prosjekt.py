import sqlite3

#Oppgave 2
class lesFilTilDatabase:
    

    def __init__(self, sal):
        self.sal = sal
        self.omraade = ""
        self.dato = ""
        self.salomraader = {}
        self.rad = 0
        self.salid = 0
        self.omraadeid = 0
        self.klokkeslett = ""
        self.teaterStykkeNavn = ""
        self.bestillingsid = 1
        self.teaterstykkeid = 0
        self.forestillingsid = 0
        self.stolid = 0
        self.stolcount = 0
        self.sete_nr_hovedscene_galleri = 505
        self.sete_nr_hovedscene_parkett = 1  

    def prosjekt(self):

        self.salid = self.lesSalID()

        #setter klokkeslett for de forskjellige teaterstykkene
        if self.salid == 1:
            self.klokkeslett = '19:00'
            self.teaterStykkeNavn = "Kongsemnene"
        else:
            self.klokkeslett = '18:30'
            self.teaterStykkeNavn = "Størst av alt er kjærligheten"

        scene = self.readfile() #legger linjene i filen i en liste 'scene'
        
        #finner ut hvilken linje som blir lest fra filen
        for linje in scene:
            if "Dato" in linje:
                self.dato = linje[5:15]

            elif linje[0] == "0" or linje[0] == "1":
                self.rad += 1
                self.salomraader[self.omraade][self.rad] = linje.strip()

            else:
                self.omraade = linje.strip()
                self.rad = 0
                self.salomraader[self.omraade] = {}
                

        self.getRader() #finner ut hvilke rader som tilhører hvilke områder, og setter deretter 
                   #self.rad og legger det inn i spørringen for å finne stolID ved hjelp av getStoler()
            

    #leser filen 
    def readfile(self):
        if self.sal == "Gamle scene":
            file_1 = open("files_needed/gamle-scene.txt","r")
        else:
            file_1 = open("files_needed/hovedscenen.txt", "r")
        scene = file_1.readlines()
        return scene

    #finner SalID til en gitt sal
    def lesSalID(self):
        con = sqlite3.connect("Teater.db")
        cursor = con.cursor()
        sql_sal = """SELECT SalID
                    FROM Sal
                    WHERE Navn = :Navn"""

        cursor.execute(sql_sal, {"Navn": self.sal})
        salRow = cursor.fetchone()
        if salRow:
            self.salid = salRow[0]
        
        con.close()
        return self.salid
        
    #finner OmrådeID til en rad - brukes i getRader()
    def lesOmraadeID(self):
        con = sqlite3.connect("Teater.db")
        cursor = con.cursor()
        sql_omraade = """SELECT OmrådeID
                    FROM Område
                    WHERE Navn = :Navn
                    AND SalID = :SalID"""
            
        cursor.execute(sql_omraade, {"Navn": self.omraade, "SalID": self.salid})
        omraadeRow = cursor.fetchone()
        if omraadeRow:
            self.omraadeid = omraadeRow[0]
        
        con.close()
        return self.omraadeid
    
    #inserter blant annet StolID inn i Billett, og committer det til databasen
    def getStoler(self, linje):
        con = sqlite3.connect("Teater.db")
        cursor = con.cursor()

        sql_teaterStykke = """SELECT TeaterStykkeID
                                FROM TeaterStykke
                                WHERE SalID = :SalID
                                AND SesongID = 1
                                AND Navn = :Navn
                                AND Klokkeslett = :Klokkeslett"""
        
        cursor.execute(sql_teaterStykke, {"SalID": self.salid, "Navn": self.teaterStykkeNavn, "Klokkeslett": self.klokkeslett})
        teaterStykkeRow = cursor.fetchone()
        if teaterStykkeRow:
            self.teaterstykkeid = teaterStykkeRow[0]

        sql_forestilling = """SELECT ForestillingsID
                                FROM Forestilling
                                WHERE TeaterStykkeID = :TeaterStykkeID
                                AND Dato = :Dato"""
        
        cursor.execute(sql_forestilling, {"TeaterStykkeID": self.teaterstykkeid, "Dato": self.dato})
        forestillingRow = cursor.fetchone()
        if forestillingRow:
            self.forestillingsid = forestillingRow[0]
            
        sql_bestilling = """SELECT BestillingsID
                            FROM Bestilling
                            WHERE ForestillingsID = :ForestillingsID
                            AND Dato = :Dato
                            AND KundeID = :KundeID"""
        
        cursor.execute(sql_bestilling, {"ForestillingsID": self.forestillingsid, "Dato": self.dato, "KundeID": 1})
        bestillingsRow = cursor.fetchone()
        
        if bestillingsRow:
            self.bestillingsid = bestillingsRow[0]
            
        sql_stol = """SELECT StolID 
                            FROM Stol
                            WHERE StolNr = :StolNr
                            AND OmrådeID = :OmrådeID
                            AND RadNr = :RadNr"""
          
        for i, stol in enumerate(linje, 1):
            
            if self.sal == "Gamle scene":
            
                if stol == "1":
                    cursor.execute(sql_stol, {"StolNr": i, "OmrådeID": self.omraadeid, "RadNr": self.rad})
                    stolRow = cursor.fetchone()
            
                    if stolRow:
                        self.stolid = stolRow[0]
                        

                    sql_billett = """INSERT INTO Billett 
                        (BestillingsID, StolID, GruppeNavn) 
                        VALUES 
                        (:BestillingsID, :StolID, :GruppeNavn)""" #setter gruppenavnet til voksen 
                    
                    cursor.execute(sql_billett, {"BestillingsID": self.bestillingsid, "StolID": self.stolid, "GruppeNavn": "Voksen"})
                    con.commit()
                
            elif self.sal == "Hovedscenen":
                
                if self.omraade == "Galleri":
                    if (stol == "0") or (stol == "x"):
                        self.sete_nr_hovedscene_galleri += 1
                
                    elif stol == "1":
                        cursor.execute(sql_stol, {"StolNr": self.sete_nr_hovedscene_galleri, "OmrådeID": self.omraadeid, "RadNr": self.rad})
                        stolRow = cursor.fetchone()
                        if stolRow:
                            self.stolid = stolRow[0]
                            

                        sql_billett = """INSERT INTO Billett 
                            (BestillingsID, StolID, GruppeNavn) 
                            VALUES 
                            (:BestillingsID, :StolID, :GruppeNavn)""" #setter gruppenavnet til voksen 
                        
                        cursor.execute(sql_billett, {"BestillingsID": self.bestillingsid, "StolID": self.stolid, "GruppeNavn": "Voksen"})
                        con.commit()

                        self.sete_nr_hovedscene_galleri += 1
                elif self.omraade == "Parkett":
                    
                    if (stol == "0") or (stol == "x"):
                        
                        self.sete_nr_hovedscene_parkett += 1
                
                    elif stol == "1":
                        
                        cursor.execute(sql_stol, {"StolNr": self.sete_nr_hovedscene_parkett, "OmrådeID": self.omraadeid, "RadNr": self.rad})
                        stolRow = cursor.fetchone()
                        if stolRow:
                            self.stolid = stolRow[0]
                            
                        self.sete_nr_hovedscene_parkett += 1
                        sql_billett = """INSERT INTO Billett 
                            (BestillingsID, StolID, GruppeNavn) 
                            VALUES 
                            (:BestillingsID, :StolID, :GruppeNavn)""" #setter gruppenavnet til voksen 
                        
                        cursor.execute(sql_billett, {"BestillingsID": self.bestillingsid, "StolID": self.stolid, "GruppeNavn": "Voksen"})
                        con.commit()

                        

        con.close()

    def getRader(self):
        
        for salOmraade in self.salomraader:
            self.omraade = salOmraade
            self.omraadeid = self.lesOmraadeID() #returnerer omraadeid-en
            count = len(self.salomraader[salOmraade]) #teller antall rader (linjer) det er i hvert område
            for i in range (count, 0, -1):
                linje = self.salomraader[salOmraade][i]
                self.rad = count - (i - 1)
                
                if self.dato != "" and self.omraade != "":
                    self.getStoler(linje) #legger self.rad inn i spørringen for å finne stolID
    

#Sjekker om filen er tom
def is_file_empty():
    conn = sqlite3.connect("Teater.db")
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='table'")
    count = c.fetchone()[0]
    conn.close()
    if count == 0:
        return True
    else:
        return False

#Sjekker om databasen er tom
def is_database_empty():
    conn = sqlite3.connect("Teater.db")
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM TeaterStykke")
    count = c.fetchone()[0]
    conn.close()
    if count == 0:
        return True
    else:
        return False

#Initialiserer databasen med tabeller fra Rammeverk.sql
def create_database():
    conn = sqlite3.connect("Teater.db")
    c = conn.cursor()
    with open("Schema.sql") as f:
        sql_statements = f.read().split(';')
        for statement in sql_statements:
            c.execute(statement)
    conn.commit()
    conn.close()

#Oppgave 1
def insert_data():
    conn = sqlite3.connect("Teater.db")
    c = conn.cursor()
    with open("Insert.sql") as f:
        sql_statements = f.read().split(';')
        for statement in sql_statements:
            c.execute(statement)
    conn.commit()
    conn.close()

#Sjekker om det har blitt lest fra fil
def has_been_read_from_file():
    conn = sqlite3.connect("Teater.db")
    c = conn.cursor()
    c.execute("SELECT COUNT(StolID) FROM Billett")
    result = c.fetchall()
    conn.close()
    if result[0][0] == 0:
        return False
    else:
        return True
    

#Oppgave 3
def buy_9_tickets():
    conn = sqlite3.connect("Teater.db")
    c = conn.cursor()
    c.execute("""SELECT Område.OmrådeID, Stol.RadNr, Område.Navn, COUNT(Stol.StolID) AS AntallLedige 
              FROM Sal INNER JOIN Område ON Område.SalID = Sal.SalID 
              INNER JOIN Stol ON Stol.OmrådeID = Område.OmrådeID 
              WHERE Sal.SalID = 2 AND Stol.StolID NOT IN (
              SELECT Billett.StolID 
              FROM Forestilling 
              INNER JOIN Bestilling ON Bestilling.ForestillingsID = Forestilling.ForestillingsID 
              INNER JOIN Billett ON Billett.BestillingsID = Bestilling.BestillingsID 
              WHERE Forestilling.ForestillingsID = 6) 
              GROUP BY Stol.RadNr, Område.Navn 
              ORDER BY AntallLedige DESC""")
    result = c.fetchone()
    c.execute("""SELECT Stol.StolID 
              FROM Sal 
              INNER JOIN Område ON Område.SalID = Sal.SalID 
              INNER JOIN Stol On Stol.OmrådeID = Område.OmrådeID 
              WHERE Område.OmrådeID = ? AND Stol.RadNr = ? AND Stol.StolID NOT IN ( 
              SELECT Billett.StolID 
              FROM Forestilling 
              INNER JOIN Bestilling ON Bestilling.ForestillingsID = Forestilling.ForestillingsID 
              INNER JOIN Billett ON Billett.BestillingsID = Bestilling.BestillingsID)""", (result[0], result[1]))
    result = c.fetchall()
    c.execute("SELECT BestillingsID FROM Bestilling ORDER BY BestillingsID DESC")
    bestillingsid = c.fetchone()[0]
    bestillingsid += 1
    for i in range(9):
        c.execute("INSERT INTO Billett VALUES (?, ?, ?)", (bestillingsid, result[i][0], "Ordinær"))
        c.execute("INSERT INTO Bestilling VALUES (?, ?, ?, ?, ?)", (bestillingsid, 1, 6, "2024-02-03", "18:30"))
        bestillingsid += 1
    #Finne pris
    c.execute("""SELECT PrisGruppe.Pris 
              FROM PrisGruppe 
              INNER JOIN TeaterStykke ON TeaterStykke.TeaterStykkeID = PrisGruppe.TeaterStykkeID 
              WHERE TeaterStykke.TeaterStykkeID = 2 AND PrisGruppe.GruppeNavn = 'Ordinær'""")
    pris = c.fetchone()[0]
    conn.commit()
    conn.close()
    print("Da er 9 billetter kjøpt til forestillingen 'Størst av alt er kjærligheten' den 3. februar 2024 kl. 18:30.")
    print("Pris for 9 billetter: " + str(pris * 9) + " kr")


#Oppgave 4
def sold_seats_given_date(date):
    conn = sqlite3.connect("Teater.db")
    c = conn.cursor()
    c.execute("""SELECT TeaterStykke.Navn, COUNT(Billett.StolID) AS AntallBilletter 
              FROM Forestilling 
              LEFT JOIN TeaterStykke ON TeaterStykke.TeaterStykkeID = Forestilling.TeaterStykkeID 
              LEFT JOIN Bestilling ON Bestilling.ForestillingsID = Forestilling.ForestillingsID 
              LEFT JOIN Billett ON Billett.BestillingsID = Bestilling.BestillingsID 
              WHERE Forestilling.Dato =  ? 
              GROUP BY TeaterStykke.Navn""", (date,))
    result = c.fetchall()
    conn.close()
    for row in result:
        print(row[0] + ": " + str(row[1]) + " billett(er) solgt")

def get_date():
    print("Skriv inn dato på formatet dd-mm-yyyy")
    day = input("Dag: ")
    if len(day) != 2:
        while len(day) != 2:
            print("Dagen må være på to siffer")
            day = input("Dag: ")
    month = input("Måned: ")
    if len(month) != 2:
        while len(month) != 2:
            print("Måneden må være på to siffer")
            month = input("Måned: ")
    year = input("År: ")
    if len(year) != 4:
        while len(year) != 4:
            print("Året må være på fire siffer")
            year = input("År: ")
    date = year + "-" + month + "-" + day
    return date

#Oppgave 5
def all_actors():
    conn = sqlite3.connect("Teater.db")
    c = conn.cursor()
    c.execute("""SELECT TeaterStykke.Navn, Person.Navn, Roller.RolleNavn 
              FROM TeaterStykke 
              INNER JOIN Roller ON Roller.TeaterStykkeID = TeaterStykke.TeaterStykkeID 
              INNER JOIN SkuespillerRoller ON SkuespillerRoller.RolleID = Roller.RolleID 
              INNER JOIN Skuespiller ON Skuespiller.PersonID = SkuespillerRoller.PersonID  
              INNER JOIN Person ON Person.PersonID = Skuespiller.PersonID""")
    result = c.fetchall()
    conn.close()
    print("SKUESPILLER § TEATERSTYKKE § ROLLE:")
    for row in result:
        print(row[1] + " § " + row[0] + " § " + row[2])

#Oppgave 6
def shows_with_most_sold_tickets():
    conn = sqlite3.connect("Teater.db")
    c = conn.cursor()
    c.execute("""SELECT TeaterStykke.Navn, Forestilling.Dato, COUNT(Billett.StolID) AS  AntallBilletter 
              FROM TeaterStykke 
              INNER JOIN Forestilling ON Forestilling.TeaterStykkeID = TeaterStykke.TeaterStykkeID 
              INNER JOIN Bestilling ON Bestilling.ForestillingsID = Forestilling.ForestillingsID 
              INNER JOIN Billett ON Billett.BestillingsID = Bestilling.BestillingsID 
              GROUP BY TeaterStykke.Navn, Forestilling.Dato 
              ORDER BY AntallBilletter DESC""")
    result = c.fetchall()
    conn.close()
    print("Forestillinger med flest solgte billetter:")
    for row in result:
        print(row[0] + ": " + row[1] + " med " + str(row[2]) + " billett(er) solgt")

#Oppgave 7
def actors_acting_together(name):
    conn = sqlite3.connect("Teater.db")
    c = conn.cursor()
    c.execute("""SELECT DISTINCT Person.Navn, TeaterStykke.Navn 
              FROM Person INNER JOIN Skuespiller ON Skuespiller.PersonID = Person.PersonID 
              INNER JOIN SkuespillerRoller ON SkuespillerRoller.PersonID = Skuespiller.PersonID 
              INNER JOIN Roller ON Roller.RolleID = SkuespillerRoller.RolleID 
              INNER JOIN AktRoller ON AktRoller.RolleID = Roller.RolleID 
              INNER JOIN Akt ON Akt.AktID = AktRoller.AktID 
              INNER JOIN TeaterStykke ON TeaterStykke.TeaterStykkeID = Roller.TeaterStykkeID 
              WHERE Akt.AktID IN (
              SELECT Akt.AktID 
              FROM Person 
              INNER JOIN Skuespiller ON Skuespiller.PersonID = Person.PersonID 
              INNER JOIN SkuespillerRoller ON SkuespillerRoller.PersonID = Skuespiller.PersonID 
              INNER JOIN Roller ON Roller.RolleID = SkuespillerRoller.RolleID 
              INNER JOIN AktRoller ON AktRoller.RolleID = Roller.RolleID 
              INNER JOIN Akt ON Akt.AktID = AktRoller.AktID 
              INNER JOIN TeaterStykke ON TeaterStykke.TeaterStykkeID = Roller.TeaterStykkeID 
              WHERE Person.Navn = ?) AND Person.Navn <> ?""", (name, name))
    result = c.fetchall()
    conn.close()
    for row in result:
        print(row[0] + " har spilt sammen med " + name + " i teaterstykket " + row[1])

def welcome():
    print("XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX\nX                                 X\nX  Velkommen til Teateret!        X\nX                                 X\nXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX")

#leser filene
def readfile():
    if has_been_read_from_file():
        print("Data har allerede blitt lest fra fil")
        return
    lesFil = lesFilTilDatabase("Gamle scene")
    lesFil.prosjekt()
    lesFil2 = lesFilTilDatabase("Hovedscenen")
    lesFil2.prosjekt()
    print("Da har dataen blitt lest fra de vedlagte filene, og skrevet inn til databasen.")
def between_queries():
    print("XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX")

def main_menu():
    welcome()
    while True:
        print("\nMeny:")
        print("1. Skriv inn inserts fra fil. (Oppgave 1)")
        print("2. Skriv inn data fra vedlagte filene. (Oppgave 2)")
        print("3. Kjøp 9 billetter til en forestilling. (Oppgave 3)")
        print("4. Hent antall solgte billetter for en gitt dato. (Oppgave 4)")
        print("5. Hent ut alle skuespillere og alle teaterstykkene. (Oppgave 5)")
        print("6. Hent ut forestillinger med flest solgte billetter. (Oppgave 6)")
        print("7. Hent ut skuespillere som har spilt sammen med en gitt skuespiller. (Oppgave 7)")
        print("8. Avslutt program")

        valg = input("Velg et alternativ: ")
        if valg == '1':
            between_queries()
            if is_database_empty():
                insert_data()
                print("Data har blitt lagt inn i databasen.")
            else:
                print("Data har allerede blitt lagt inn i databasen.")
            between_queries()
        elif valg == '2':
            between_queries()
            readfile()
            between_queries()
        elif valg == '3':
            between_queries()
            buy_9_tickets()
            between_queries()
        elif valg == '4':
            between_queries()
            sold_seats_given_date(get_date())
            between_queries()
        elif valg == '5':
            between_queries()
            all_actors()
            between_queries()
        elif valg == '6':
            between_queries()
            shows_with_most_sold_tickets()
            between_queries()
        elif valg == "7":
            between_queries()
            print("Skriv inn navnet på skuespilleren du vil søke på")
            actors_acting_together(input("Navn: "))
            between_queries()
        elif valg == '8':
            break

if __name__ == "__main__":
    if is_file_empty():
        create_database()
    main_menu()






