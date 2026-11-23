# gpon-telemetry-platform

🇬🇧 [English version](README.md)

Utrzymywałam sieć dostępową GPON — kilkadziesiąt OLT-ów i kilkanaście
tysięcy abonentów. Telemetrię z urządzeń końcowych oglądałam na gotowej
platformie producenta. Chciałam wiedzieć, jak zbudować taką platformę
od zera, więc buduję ją tutaj.

## Problem

ONT w mieszkaniu abonenta potrafi tracić moc optyczną tygodniami, zanim
ktokolwiek to zauważy. Zgłoszenie przychodzi dopiero wtedy, gdy łącze
przestaje działać — a dane, z których dało się to przewidzieć, leżały
rozproszone po urządzeniach i nikt ich nie składał w całość.

Ten projekt je składa.

## Co robi

Symulator udaje flotę urządzeń ONT i wysyła ich telemetrię: moc nadawania
i odbioru, błędy korekcji, czas pracy, temperaturę. Kolektor przyjmuje te
dane, odkłada jako metryki i wystawia reguły alertowania — na przykład
"moc odbioru spadła poniżej progu na trzech urządzeniach pod tym samym
portem OLT", co w prawdziwej sieci zwykle znaczy uszkodzone włókno
w rozdzielaczu, a nie trzy niezależne awarie.

## Jak to zbudowane

Cała infrastruktura powstaje z Terraforma — sieć, klaster AKS, rejestr
obrazów, Key Vault. Aplikacja idzie na klaster Helmem. GitHub Actions
buduje obraz, skanuje go i wdraża. Metryki zbiera Prometheus, wykresy
rysuje Grafana.

Stawia się jednym `terraform apply` i kasuje jednym `terraform destroy`,
bo płacę za to z własnej kieszeni.

## Status

- [x] szkielet repozytorium
- [ ] sieć w Terraformie
- [ ] klaster AKS, rejestr obrazów, Key Vault
- [ ] symulator i kolektor
- [ ] wdrożenie Helmem
- [ ] pipeline CI/CD
- [ ] alerty i pulpit w Grafanie

## Dokumentacja

- [Architektura](docs/architecture.md)
- [Słownik pojęć GPON](docs/gpon-glossary.md)
- [Decyzje projektowe](docs/decisions.md)
- [Runbook](docs/runbook.md)
