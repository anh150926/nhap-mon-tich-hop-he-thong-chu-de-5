"""Đọc API theo ID để đối soát; tách số quan hệ gọi khỏi số HTTP request, không đọc chéo DB.
Chủ trì TV3; mã việc CMP01. Chỉ là khung, chưa thực thi demo.
"""
import argparse
import sys


def main() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--profile', choices=('p2p_3app','p2p_4app','hub_3app','hub_4app'), default='p2p_3app')
    parser.parse_args()
    raise NotImplementedError('TV3/CMP01: script mới là khung; cần triển khai trước khi chạy demo.')


if __name__ == '__main__':
    main()
