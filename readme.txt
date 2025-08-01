Prosjektoppgave 2024 - Datamodellering og databasesystemer

Oppskrift:

1. Last ned alle nødvendige filer: Schema.sql, Insert.sql, Teater.db og Prosjekt.py. Dette vil ligge i mappen 
   som heter "Prosjekt_gruppe16". Filene fra oppgave 2 - "gamle-scene.txt" og "hovedscenen.txt", ligger i en egen 
   mappe kalt "files_needed".

2. Åpne terminalen og gå inn i mappen "Prosjekt_gruppe16".
   Når du er inne i mappen, kjør kommandoen "python Prosjekt.py", for å åpne prosjektet. 
   Når databasen lages, vil Schema.sql bli kjørt av seg selv.

3. Du har nå fått en meny med med 8 alternativer. Naviger deg gjennom disse for å utføre de forskjellige oppgavene.
   NB!: Du burde kjøre alternativ 1 først. Dette er fordi alternativet legger inn dataen i databasen. 

4. Eksempeldata - input: Punkt 4: "03-02-2024", "01-02-2024"
                         Punkt 7: "Arturo Scotti", "Jo Saberniak"


 
Antagelser:
- Vi antar at hver oppgave/stilling på nettsiden er en egen stilling. Eksempel “Regi” er en stilling 
  og “Regi og musikk-utvelgelse" er en annen stilling.
- Vi anser at en ansatt er en som jobber på skuespillet, men som ikke er en skuespiller 
- Rollene til Kongsemne har blitt oppdatert siden oppgaven har blitt lagt ut, så “Guttorm Ingesson” 
  finnes ikke lengre og rollene “Trønder” og “Bård Bratte” er lagt til. Vi har derfor disse redaksjonelle endringene 
  i vår database også. 
- Vi antar at rollene “Baard Bratte” og “Paal Flida” begge er beskrevet som Trøndere
- Vi antar at rollen “Baard Bratte” er med i akt 1 og 2 (for enkelhetens skyld) siden vi ikke 
  finner informasjon om akter til nettsiden.



Endringer i DB1:
- Vi har endret på ER-diagram, relasjonsdatabase og SQL kode da vi så at vi kunne løse oppgaven på en bedre måte. 
  Ny løsning ligger vedlagt med DB2. 
- Endringene våre inkluderer fjerning av de fleste relasjonsklasse-tabellene da vi heller satte fremmednøkler i 
  enitetsklassene der det var mulig. Vi endret også på oppsettet til kjøp av billett, og gjorde blant annet om 
  Billett-entitetsklassen til en relasjonsklasse, og gjorde om den svake klassen "Pris" til en relasjonsklasse 
  "PrisGruppe" mellom "Kundegruppe" og "TeaterStykke".



Generelle kommentarer:
- I oppgaven står det at vi ikke trenger å inkludere produksjonslaget, men vi bestemte oss for å gjøre det allikevel.




