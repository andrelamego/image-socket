import socket
import struct
import sys
from pathlib import Path

# Protocolo:
#   [4 bytes big-endian uint32] tamanho do payload
#   [4 bytes] extensão com padding de nulos  ex: b"png\x00"
#   [N bytes] dados binários da imagem


def send_image(image_path: str, host: str = "127.0.0.1", port: int = 9000) -> None:
    path = Path(image_path)
    if not path.exists():
        print(f"✗ Arquivo não encontrado: {image_path}")
        sys.exit(1)

    data = path.read_bytes()
    extension = path.suffix.lstrip(".").lower()[:4]

    ext_bytes = extension.encode("ascii").ljust(4, b"\x00")
    header = struct.pack(">I", len(data)) + ext_bytes

    print(f"Conectando a {host}:{port} ...")

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.connect((host, port))
        print(f"Conectado. Enviando '{path.name}' ({len(data):,} bytes, ext: .{extension})")

        # Envia cabeçalho + dados
        sock.sendall(header + data)
        print("Envio concluído. Aguardando confirmação do servidor...")

        #byte de status
        status = sock.recv(1)
        if status == b"\x01":
            print("Servidor confirmou: imagem salva com sucesso.")
        else:
            print("Servidor reportou erro ao salvar a imagem.")


def main() -> None:
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    image_path = sys.argv[1]
    host = sys.argv[2] if len(sys.argv) > 2 else "127.0.0.1"
    port = int(sys.argv[3]) if len(sys.argv) > 3 else 9000

    send_image(image_path, host, port)


if __name__ == "__main__":
    main()