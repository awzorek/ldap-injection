# Wstęp
Najważniejsze wiadomości w pigułce.

## LDAP
*Lightweight Directory Access Protocol* to protokół służący do wymiany danych w oparciu o TCP/IP. Jego głównym zadaniem jest obsługa usług katalogowych, czyli baz danych w formie obiektów, które opisują użytkowników sieci oraz dostępne zasoby. Najbardziej znanym przykładem wykorzystania LDAP jest system Microsoft Active Directory.

LDAP działa w architekturze klient-serwer. Serwery LDAP przechowują dane w strukturze zwanej **drzewem katalogów** (rys. 1). Klient, łącząc się z serwerem, wysyła zapytanie, a serwer odpowiada, zwracając żądane informacje lub wskazując inne źródło (np. inny serwer LDAP).

Dane w katalogach  zapisane są w postaci **wpisów**, czyli pojedynczych rekordów opisujących konkretny obiekt, np. użytkownika, urządzenie czy grupę. Każdy wpis jest przypisany do jednej lub wielu **klas**, które definiują jego typ i określają, jakie informacje mogą być w nim zawarte. Z kolei każda klasa składa się z zestawu **atrybutów**, czyli nazwanych właściwości opisujących szczegółowe cechy wpisu, takie jak imię, adres e mail czy numer identyfikacyjny. Dzięki takiej strukturze katalogi są elastyczne i pozwalają na jednoznaczne oraz uporządkowane przechowywanie danych.

| ![Drzewo katalogów LDAP](https://www.openldap.org/doc/admin24/intro_dctree.png) |
|:--:|
| *Rys. 1. Drzewo katalogów LDAP ([źródło](https://www.openldap.org/doc/admin24/guide.html#What%20is%20LDAP))* |

Wpisy układają się w strukturę drzewa katalogów (rys. 1) i każdy z nich posiada jednoznaczny identyfikator w postaci **DN** (*Distinguished Name*). Przykładowo, użytkownik o identyfikatorze `uid=babs` ma przypisany DN: `uid=babs,ou=People,dc=example,dc=com`.

### Filtry wyszukiwania
Filtr wyszukiwania służy do określenia, jakie obiekty mają zostać zwrócone i zapisuje się go w nawiasach w formie prostych wyrażeń logicznych, np. `(atrybut=wartość)`. Można stosować operatory logiczne, takie jak `(&(...)(...))` dla AND, gdzie wszystkie warunki muszą być spełnione, oraz `(|(...)(...))` dla OR, gdzie wystarczy spełnienie jednego z nich. Należy pamiętać, że jeśli użytkownik poda kilka filtrów jednocześnie, system uwzględni wyłącznie pierwszy, a pozostałe zostaną pominięte. W praktyce oznacza to, że zawsze działa tylko jeden filtr, niezależnie od liczby podanych.

W filtrach często używa się znaku `*`, który pełni rolę wildcarda, pozwalając zarówno na wyszukiwanie wszystkich obiektów (np. `(objectClass=*)`, co zawsze zwraca wynik prawdziwy, ponieważ każdy wpis posiada jakąś klasę), jak i na dopasowywanie wartości częściowych (np. `(name=J*)`, które może zwrócić takie rekordy jak *Jan* czy *Janina*).

## LDAP Injection
LDAP Injection jest rodzajem ataku podobnym do SQL Injection, ponieważ wykorzystuje zbliżone metody eksploatacji. Polega na **manipulowaniu danymi** wprowadzanymi przez użytkownika w aplikacjach internetowych, które budują zapytania LDAP. Celem takiego działania może być nieautoryzowany dostęp do informacji w bazie, ich modyfikacja albo podniesienie posiadanych uprawnień. Szczególnie podatne na ten typ ataku są systemy, które nie stosują właściwego filtrowania danych wejściowych.

# Przygotowanie środowiska
Do ćwiczeń z podatnością LDAP Injection wykorzystana zostanie aplikacja symulująca system firmowy służący do zarządzania zasobami organizacji. Klient komunikuje się z serwerem LDAP ([OpenLDAP](https://www.openldap.org/)), przesyłając do niego różnego rodzaju zapytania, sprawdzane jedynie pod kątem poprawności konstrukcji filtrów (m.in. redukuje nadmiarowe nawiasy). Niestety, programiści nie wykazali się dużą starannością – aplikacja zawiera liczne błędy oraz podatności, które czynią ją celem dla ataków.

## Wymagania wstępne
- Git
- Python 3
- pip
- Docker i Docker Compose

## Uruchomienie 
```bash
$ git clone https://github.com/awzorek/ldap-injection.git
$ cd ldap-injection
$ pip install -r requirements.txt
$ docker-compose up -d
$ python app.py
```
Następnie uruchom przeglądarkę internetową i otwórz adres [`http://127.0.0.1:5000`](http://127.0.0.1:5000).

# Zadania
Mając opanowane podstawy, możesz rozpocząć pracę z aplikacją. Poniżej znajdziesz zestaw zadań dotyczących podatności typu LDAP Injection. W części z nich ukryte są flagi w formacie `baiim{...}`. Jeśli napotkasz trudności, do każdego zadania przygotowana została pomocna wskazówka.

## Zadanie 1. Omijanie kontroli dostępu
Aplikacja, po uruchomieniu, powinna wyświetlać stronę logowania, zawierającą dwa pola tekstowe do wprowadzenia nazwy użytkownika oraz hasła.

Jak, Twoim zdaniem, mogłoby wyglądać zapytanie, które jest wysyłane do serwera LDAP po pomyślnym przesłaniu formularza logowania (podaniu loginu i hasła) w celu uwierzytelnienia?

<details> 
  <summary>Wskazówka</summary>
    Sukces uwierzytelnienia zależy od <strong>spełnienia obu kryteriów jednocześnie</strong>: poprawnego <strong>loginu (prawda)</strong> oraz odpowiadającego mu <strong>hasła (prawda)</strong>.
</details>

**Twoim zadaniem jest, nie znając loginu ani hasła żadnego użytkownika, spróbować obejść kontrolę dostępu i skutecznie się uwierzytelnić.**

Jaka jest nazwa użytkownika, jego poziom uprawnień oraz znaleziona flaga?

## Zadanie 2. Podniesienie uprawinień
W panelu użytkownika przejdź do zakładki „Dokumenty”. Znajdziesz tam listę dokumentów, do których dostęp posiada konto, na którym jesteś zalogowany. Zasada jest prosta: użytkownik o wyższym poziomie uprawnień ma dostęp zarówno do dokumentów przypisanych do jego poziomu, jak i do wszystkich niższych (o ile takie istnieją). Wiadomo, że poziom dokumentu określany jest przez tekstowy atrybut `securityLevel`.

Jak, Twoim zdaniem, mogłoby wyglądać zapytanie kierowane do serwera LDAP, które służy do pobrania dokumentów przypisanych do określonego poziomu (lub kilku poziomów) uprawnień?

<details> 
  <summary>Wskazówka</summary>
    Sprawdzamy <strong>dwa kryteria naraz</strong>: po pierwsze, czy obiekt jest typu <code>document</code>, a po drugie, czy jego atrybut <code>securityLevel</code> odpowiada jednemu z poziomów dostępnych dla użytkownika. Jeśli użytkownik ma dostęp do kilku poziomów, filtr uwzględnia wszystkie te wartości, tak aby wynik zawierał dokumenty spełniające choć jeden z dopuszczalnych warunków.
</details>

**Twoim zadaniem jest, nie mając wyższych uprawnień, wyświetlić wszystkie dokumenty wymagające wyższego poziomu dostępu ze wszystkich wyższych poziomów.**

Jaka jest znaleziona flaga?

## Zadanie 3. Ujawnianie informacji
Wróć do panelu użytkownika i przejdź do zakładki „Zasoby”. Znajdziesz tam rozwijaną listę z dostępnymi typami zasobów, do których dostęp posiada konto, na którym jesteś zalogowany. Po wybraniu interesującego Cię typu zostanie wyświetlona pełna lista zasobów wraz ze szczegółowymi informacjami na ich temat. Wiadomo, że poziom uprawnień jest filtrowany wyłącznie po stronie aplikacji klienta i nie jest przekazywany do serwera.

Jak, Twoim zdaniem, mogłoby wyglądać zapytanie wysyłane do serwera LDAP, które zwróci wszystkie zasoby określonego typu?

<details> 
  <summary>Wskazówka</summary>
    Jak już pewnie wiesz, w środowisku LDAP każdy obiekt posiada zestaw atrybutów opisujących jego charakter. Jednym z kluczowych atrybutów jest ten, który definiuje <strong>klasę obiektu</strong>. Jeśli celem jest uzyskanie listy wszystkich elementów należących do jednej kategorii, należy skonstruować filtr, który odwołuje się właśnie do tego atrybutu.
</details>

**Twoim zadaniem jest, nie mając wyższych uprawnień, wyświetlenie wszystkich typów zasobów dostępnych na każdym poziomie uprawnień.**

Jaka jest znaleziona flaga?

## Zadanie 4. Mitygacja
[Otwórz stronę](https://ldap3.readthedocs.io/en/latest/) z dokumentacją biblioteki `ldap3` i zapoznaj się z funkcją `escape_filter_chars()`. Dowiedz się, czym jest *escaping* oraz w jakim dokumencie został on zdefiniowany, sprawdzając przy tym, jakie znaki zostały tam wymienione. Następnie przejrzyj zawartość [strony OWASP](https://cheatsheetseries.owasp.org/cheatsheets/LDAP_Injection_Prevention_Cheat_Sheet.html), aby uzyskać pełny kontekst.

Sprawdź, korzystając z logów, jak wyglądają obecnie zapytania wysyłane do serwera. Wykonaj poniższą komendę i przeanalizuj, jak wyglądały zapytania przesłane w poprzednich zadaniach:
```bash
$ docker logs openldap
```

**Twoim zadaniem jest wprowadzenie modyfikacji w aplikacji klienta, które zabezpieczą ją przed podatnością LDAP Injection.**

<details> 
  <summary>Wskazówka</summary>
    Przejrzyj plik <code>routes.py</code> i zlokalizuj fragmenty kodu, w których konstruowane są zapytania i wysyłane do serwera LDAP.
</details>

Po wprowadzeniu modyfikacji zweryfikuj, czy aplikacja została odpowiednio zabezpieczona (np. wykonaj ponownie zadanie nr 1). Ponownie sprawdź logi serwera i porównaj, jak wyglądają przesyłane zapytania w stosunku do tych przed modyfikacjami.