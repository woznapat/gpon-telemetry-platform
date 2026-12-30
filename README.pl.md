# gpon-telemetry-platform

🇬🇧 [English version](README.md)

Utrzymywałam sieć dostępową GPON: kilkadziesiąt OLT-ów i kilkanaście
tysięcy abonentów. Telemetrię z urządzeń końcowych oglądałam na gotowej
platformie producenta. Chciałam wiedzieć, jak zbudować taką platformę
od zera, więc buduję ją tutaj.

![Pulpit Grafany: jeden ONT powoli traci moc optyczną](docs/images/grafana-dashboard.png)

*Niebieska linia to ONT, który traci moc optyczną. Alarm włącza się, gdy
abonent nadal jest online.*

> **Dane są syntetyczne.** Pochodzą z wymiennego źródła, które modeluje typowe
> zachowanie sieci GPON: degradację sygnału, awarie u abonentów i błędy rosnące
> wraz ze spadkiem mocy. W produkcji ten sam eksporter odpytywałby OLT-y przez
> SNMP.

## Problem

ONT w mieszkaniu abonenta potrafi tracić moc optyczną tygodniami, zanim
ktokolwiek to zauważy. Zgłoszenie przychodzi dopiero wtedy, gdy łącze
przestaje działać, a dane, z których dało się to przewidzieć, leżały
rozproszone po urządzeniach i nikt ich nie składał w całość.

Ten projekt je składa.

## Jak to działa

```mermaid
flowchart LR
    subgraph exporter["gpon-exporter (Python)"]
        source["Źródło danych<br/>dziś symulator, później SNMP"] --> metrics["/metrics"]
    end
    prometheus["Prometheus"] -- "odczyt co 15 s" --> metrics
    prometheus -- "aktywne alarmy" --> alertmanager["Alertmanager"]
    grafana["Grafana"] -- "zapytania" --> prometheus
```

Źródło danych jest wymienne. Dziś symuluje 126 ONT-ów na dwóch OLT-ach.
W produkcji odpytywałoby OLT przez SNMP, a reszta eksportera zostałaby bez
zmian.

## Szybki start

Potrzebny jest Docker z Compose.

```bash
git clone https://github.com/woznapat/gpon-telemetry-platform.git
cd gpon-telemetry-platform
docker compose up -d
```

| Usługa | Adres | Uwagi |
| --- | --- | --- |
| Grafana | http://localhost:3000 | `admin` / `admin`, pulpit **GPON Overview** |
| Prometheus | http://localhost:9090 | alarmy pod `/alerts` |
| Alertmanager | http://localhost:9093 | pogrupowane alarmy |
| Eksporter | http://localhost:8000/metrics | surowe metryki |

Symulator ma trzy wbudowane usterki, więc wszystkie alarmy włączają się
w ciągu około 12 minut. Sprzątanie: `docker compose down -v`.

## Alarmy

| Alarm | Warunek | Dlaczego |
| --- | --- | --- |
| `OntOpticalPowerLow` | poniżej -27 dBm przez 5 min | Brudne złącze albo zagięte włókno. Wyprzedza awarię: abonent jest jeszcze online. |
| `OntDown` | offline przez 10 min | Krótsze przerwy to zwykle restart u klienta. Czekanie ogranicza fałszywe alarmy. |
| `PonPortOverloaded` | więcej niż 64 ONT-y | 1:64 to typowy podział projektowy. Więcej ONT-ów to mniej pasma dla każdego. |

![Trzy aktywne alarmy w Prometheusie](docs/images/prometheus-alerts.png)

## Decyzje projektowe

- **ONT offline nie podaje mocy, zamiast podawać 0.** 0 dBm to prawdziwy
  i bardzo silny sygnał, więc martwy ONT wyglądałby na zdrowy.
- **Pulpit i alarmy są kodem.** Po skasowaniu kontenerów i danych wszystko
  wraca bez jednego kliknięcia.
- **Wersje obrazów są przypięte.** Każdy, kto sklonuje repozytorium, dostaje
  ten sam zestaw.
- **Usterki są stałe, nie losowe.** Każdy pokaz wywołuje te same alarmy.

## Znane ograniczenia

- Dane są symulowane, a degradacja jest dużo szybsza niż w prawdziwej sieci.
- Alertmanager grupuje alarmy, ale jeszcze nigdzie ich nie wysyła.
- Nie ma alarmu na awarię samego eksportera.
- Nie ma jeszcze testów automatycznych.

## Układ repozytorium

| Ścieżka | Zawartość |
| --- | --- |
| `app/gpon-exporter/` | eksporter i symulator w Pythonie |
| `observability/` | konfiguracja Prometheusa, Alertmanagera i Grafany |
| `infra/` | Terraform dla Azure |
| `docker-compose.yml` | środowisko lokalne |

## Status

- [x] Eksporter z wymiennym źródłem danych
- [x] Prometheus, Alertmanager i Grafana w Docker Compose
- [x] Alarmy i pulpit jako kod
- [x] Sieć Azure w Terraformie
- [ ] Klaster AKS, rejestr obrazów i zdalny stan
- [ ] Wdrożenie Helmem
- [ ] CI/CD w GitHub Actions z OIDC