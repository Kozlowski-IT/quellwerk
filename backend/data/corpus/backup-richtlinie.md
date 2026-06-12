# Backup-Richtlinie

Regelt die Datensicherung aller produktiven Systeme der Muster & Söhne GmbH.

## Sicherungszyklen
Produktive Server werden täglich um 02:00 Uhr vollständig gesichert. Datenbanken erhalten zusätzlich stündliche inkrementelle Sicherungen während der Geschäftszeiten.

## Aufbewahrungsfristen
Tägliche Sicherungen werden 30 Tage aufbewahrt, wöchentliche Sicherungen 3 Monate und monatliche Sicherungen 12 Monate. Jahressicherungen zum Geschäftsjahresende werden 10 Jahre archiviert.

## Verschlüsselung und Lagerung
Alle Sicherungen werden mit AES-256 verschlüsselt und zusätzlich an einem externen Standort (Off-site) gelagert. Die Schlüsselverwaltung erfolgt getrennt von den Sicherungsmedien.

## Wiederherstellungstests
Vierteljährlich wird eine vollständige Wiederherstellung stichprobenartig getestet und das Ergebnis dokumentiert. Verantwortlich ist die IT-Abteilung; der Bericht geht an die Geschäftsführung.
