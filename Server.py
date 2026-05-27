import socket
import hashlib
import struct
import os
import sys
from pathlib import Path
from datetime import datetime

HOST = sys.argv[1] if len(sys.argv) > 1 else "0.0.0.0"
PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 9000

PICTURES_DIR = Path.home() / "Pictures"
PICTURES_DIR.mkdir(parents=True, exist_ok=True)

def receive_all(conn: socket.socket, length: int) -> bytes:
    buf = bytearray()
    while len(buf) < length:
        chunk = conn.recv(length - len(buf))
        if not chunk:
            raise ConnectionError("Conexão encerrada antes de receber todos os dados.")
        buf.extend(chunk)
    return bytes(buf)


def handle_client(conn: socket.socket, addr: tuple) -> None:
    print(f"[{datetime.now():%H:%M:%S}] Conexão de {addr[0]}:{addr[1]}")
    try:
        header = receive_all(conn, 8)
        payload_size = struct.unpack(">I", header[:4])[0]
        extension = header[4:8].rstrip(b"\x00").decode("ascii", errors="replace")

        print(f"Aguardando {payload_size:,} bytes (ext: .{extension})")

        data = receive_all(conn, payload_size)

        # Nome do arquivo = SHA-256 hex + extensão
        digest = hashlib.sha256(data).hexdigest()
        ext = f".{extension}" if extension else ".bin"
        dest = PICTURES_DIR / f"{digest}{ext}"

        if dest.exists():
            print(f"Arquivo já existe (hash idêntico): {dest}")
        else:
            dest.write_bytes(data)
            print(f"Salvo em: {dest}  ({len(data):,} bytes)")

        # Responde com status OK
        conn.sendall(b"\x01")

    except Exception as exc:
        print(f"Erro ao processar cliente: {exc}")
        try:
            conn.sendall(b"\x00")
        except Exception:
            pass
    finally:
        conn.close()


def main() -> None:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as srv:
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        srv.bind((HOST, PORT))
        srv.listen(5)
        print(f"Servidor escutando em {HOST}:{PORT}")
        print(f"Imagens serão salvas em: {PICTURES_DIR}\n")

        while True:
            conn, addr = srv.accept()
            handle_client(conn, addr)


if __name__ == "__main__":
    main()