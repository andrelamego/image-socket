# image-socket

Envia uma imagem binária via TCP de um cliente para um servidor.  
O servidor salva o arquivo em `~/Pictures/` usando o SHA-256 do conteúdo como nome.

Funciona em **Windows, Linux e macOS**

---

## Arquivos

| Arquivo | Descrição |
|---|---|
| `server.py` | Servidor TCP — recebe e salva a imagem |
| `client.py` | Cliente TCP — lê e envia o arquivo |

---

## Como usar

**1. Suba o servidor**
```bash
python server.py
# ou com host/porta customizados:
python server.py 0.0.0.0 9000
```

**2. Envie uma imagem**
```bash
python client.py foto.jpg
# ou com host/porta customizados:
python client.py imagem.png 192.168.1.10 9000
```

---

## Protocolo

Cabeçalho fixo de **8 bytes** enviado antes dos dados:

```
[4 bytes]  tamanho do payload  (uint32, big-endian)
[4 bytes]  extensão do arquivo com padding de nulos  ex: b"png\x00"
[N bytes]  dados binários da imagem
```

O servidor responde **1 byte**: `0x01` (OK) ou `0x00` (erro).

---

## Destino dos arquivos

| Sistema | Pasta |
|---|---|
| Linux / macOS | `~/Pictures/` |
| Windows | `C:\Users\<usuário>\Pictures\` |

O nome do arquivo salvo é o **SHA-256 hex** do conteúdo + extensão original.  
Arquivos com conteúdo idêntico não são sobrescritos.

```
~/Pictures/3a7f2bc1d4e...f09.jpg
```
