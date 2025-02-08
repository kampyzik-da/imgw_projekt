# Projekt - Kamil Pyzik


### Opis projektu

Projekt umożliwia pobieranie, przetwarzanie, wizualizację i 
prognozowanie danych pogodowych z serwisu IMGW. Dane obejmują 
temperaturę, opady oraz dane synoptyczne, które można analizować 
pod kątem statystyk i trendów historycznych.

W projekcie rozwijany będzie pakiet o nazwie `meteopy`, który będzie pozwalał na analityczne interkacje z danymi publicznymi z Instytutu Meteorologii i Gospodarki Wodnej.

### Uruchomienie

Chcąc uruchomić projekt należy utworzyć wirtualne 
środowisko oraz zainstalować zależności. Korzystać z projektu można 
poprzez bibliotekę click. Można wybrać opcje download, basic-summary 
lub full_analysis. Następnie program poprosi użytkownika o podanie danych.

### Kluczowe funkjonalności

**Pobieranie danych** - klasa IMGWDataFetcher służy do pobierania danych
pogodowych z serwisu IMGW z formacie ZIP i je rozpakowuje

**Przetwarzanie danych** - klasa IMGWDataHandler dzieli dane na pliki
według stacji oraz robi na nich preprocessing

**Analiza i wizualiacja** - klasa IMGWDataVisualizer umożliwia generowanie
wykresu średniej temperatury oraz dobowej sumy opadów

**Obliczanie statystyk** - klasa IMGWStatistics analizuje dane, oblicza 
podstawowe statystyki, takie jak średnia, mediana, odchylenie standardowe,
kwartyle oraz oblicza współczynnik korelacji między danymi

**Prognozowanie** - klasa IMGWSimpleForecaster na podstawie regresji liniowej 
tworzy wykres proponowanej temperatury i opadów na kolejne 30 dni

### Autorskie rozwiązania

**Dynamiczne pobieranie danych** – pliki są pobierane tylko wtedy, 
gdy nie istnieją lokalnie.

**Obsługa różnych zakresów czasowych** – system obsługuje dane 
historyczne sięgające lat 50-tych XX wieku.

**Elastyczny system plików** – dane są automatycznie organizowane 
w katalogach według kategorii i stacji.

**Interaktywna obsługa użytkownika** – system pozwala wybierać stacje, 
lata oraz okresy analizy w sposób intuicyjny.

**Automatyczna analiza korelacji** – możliwość sprawdzenia związku 
między temperaturą a opadami oraz opadami a pokrywą śnieżną.
