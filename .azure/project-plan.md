# Projektplan: Hobbybutik

## Mål
Bygg en liten, svenskspråkig webbshop som kan köras lokalt av en ensam operatör. Första versionen ska stödja produktvisning, kundbeställningar och rollbaserad åtkomst. Betalning och frakt ingår inte.

## Teknik
- Frontend: HTML, CSS och vanilla JavaScript.
- Backend: Python med FastAPI och REST-endpoints.
- Databas: PostgreSQL.
- Lokal körning: Docker Compose för frontend, API och databas.
- CI: GitHub Actions för pull requests och pushar; kör backendtester, lintning och validering/bygg av containrar.
- CD: Ingår inte ännu. Driftsättningsmål och miljö ska väljas innan automatisk driftsättning läggs till.

## Funktioner
- Publik produktlista med namn, beskrivning, pris och tillgänglig status.
- Kundkonto: registrering och inloggning.
- Kund kan skapa en beställning och endast läsa sina egna beställningar.
- Admin kan skapa, läsa, uppdatera och ta bort produkter samt läsa alla beställningar.
- Inga betalnings-, frakt- eller externa integrationsflöden.
- Endast syntetiska exempeldata i utveckling och test.

## API och datamodell
- `users`: e-post, säkert lösenordshash och roll (`customer` eller `admin`).
- `products`: namn, beskrivning, pris och aktiv/inaktiv status.
- `orders` och `order_items`: ägare, tidsstämpel, status samt produkt-, antal- och prisögonblicksbilder vid beställning.
- Publika `GET /products`; autentiserade orderendpoints; adminskyddade produktändringar och orderöversikt.
- Kundåtkomst till order filtreras på servern utifrån inloggad användare; klienten får aldrig ange en annan användares identitet som auktoritet.
- Skapa order och orderrader i en databastransaktion. Validera produktstatus och antal samt beräkna priser på servern.

## Säkerhet
- Lagra aldrig klartextlösenord; använd en modern lösenordshash.
- Autentisera alla skyddade endpoints och tillämpa roll- och ägarskapskontroller på serversidan.
- Skapa/konfigurera admin lokalt via miljövariabler eller ett uttryckligt administrationskommando, inte en publik adminregistrering.
- Validera indata, använd parametriserade databasfrågor/ORM och håll hemligheter utanför källkod och versionshantering.
- Begränsa CORS till utvecklingsorigin och servera frontend/API same-origin i Compose där det är möjligt.
- Lägg inte in verkliga personuppgifter eller produktionshemligheter i testdata.

## Verifiering
- Backendtester för autentisering, rollskydd, orderägarskap, ordervalidering och produktadministration.
- Kontrollera att en kund inte kan läsa en annan kunds order och att kundrollen inte kan använda adminendpoints.
- CI kör tester och lintning, bygger/validerar Docker-images och använder endast syntetiska data.
- Dokumentera lokal start, testkörning och konfiguration i projektets README.

## Avgränsningar och beslut som återstår
- Ingen CD förrän driftsättningsmål och miljö har valts.
- Ingen betalning, frakt, lagerhantering eller e-postverifiering i första versionen.
- Adminskapande sker genom lokal konfiguration/kommando; ingen publik administratörsinbjudan.
