# Empacotamento para Microsoft Store (MSIX)

Este projeto usa `PyInstaller` para gerar o executável Windows e `makeappx` para montar o pacote `.msix`.

## Pré-requisitos (Windows)

- Python 3.10+
- Windows 10/11 SDK (fornece `makeappx.exe` e `signtool.exe`)
- PowerShell

## 1) Build do pacote

No PowerShell, dentro da pasta do projeto:

```powershell
cd pee_time
powershell -ExecutionPolicy Bypass -File .\msix\make_msix.ps1 -Version 1.0.0.0 -Publisher "CN=SEU-PUBLISHER" -PackageName "SEU.PACKAGE.NAME"
```

Saída esperada:

- `build\PeeTime_1.0.0.0.msix`

## 2) Assinatura local para teste

Para instalar localmente antes de publicar, assine o pacote com um certificado de teste.

Exemplo (ajuste os caminhos):

```powershell
signtool sign /fd SHA256 /a /f .\certs\peetime-test.pfx /p SUA_SENHA .\build\PeeTime_1.0.0.0.msix
```

## 3) Publicação na Microsoft Store

- No Partner Center, crie o app e reserve o nome.
- Ajuste `Identity Name` e `Publisher` no `AppxManifest.xml` para bater com o Partner Center.
- Substitua os logos em `build\msix_root\Assets\*.png` por imagens PNG reais nos tamanhos exigidos.
- Envie o `.msix` assinado.

## Observações

- O manifesto inclui `runFullTrust` por ser app desktop Python empacotado.
- Para submissão real, os placeholders de logo devem ser substituídos por PNG válidos.
