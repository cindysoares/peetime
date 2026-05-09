# Pee Time (Windows + Android)

Aplicativo em Python (Kivy) para tablet que, em horários agendados, mostra um alerta em tela cheia para lembrar de ir ao banheiro.

## Requisitos

- Python 3.10+
- Dependências do arquivo `requirements.txt`

## Instalação

```bash
cd pee_time
pip install -r requirements.txt
```

## Como executar (Windows)

```bash
cd pee_time
python main.py
```

## Configurar horários

Edite `schedule.json`:

- `times`: lista de horários no formato `HH:MM`
- `duration_seconds`: duração da tela/alerta

Configuração atual:

```json
{
  "times": ["07:00", "10:00", "11:45", "13:00", "14:50", "16:10", "17:45", "19:00", "20:30"],
  "duration_seconds": 30
}
```

## Som

- Se existir `assets/water.wav`, o app toca esse arquivo.
- Se não existir, usa beep de fallback no Windows.

## Android (gerar APK)

Use Buildozer em ambiente Linux/WSL:

1. Instale o Buildozer e dependências Android SDK/NDK.
2. Dentro de `pee_time`, gere o arquivo inicial:
   - `buildozer init`
3. No `buildozer.spec`, ajuste pelo menos:
   - `source.include_exts = py,png,jpg,kv,atlas,wav,json`
   - `requirements = python3,kivy`
   - `title = Pee Time`
   - `package.name = peetime`
   - `package.domain = org.example`
4. Gere o APK:
   - `buildozer -v android debug`

O APK será gerado em `bin/`.

## Windows Store (MSIX)

Configuração de empacotamento para Microsoft Store disponível em:

- `msix/README_WINDOWS_STORE.md`
- `msix/make_msix.ps1`
- `msix/AppxManifest.xml`
