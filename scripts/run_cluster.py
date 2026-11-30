"""Khởi chạy/dừng từng tiến trình theo profile, kiểm tra health/cổng, truyền cấu hình và đường dẫn runtime.
Chủ trì TV3; mã việc RUN01. Chỉ là khung, chưa thực thi demo.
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
    raise NotImplementedError('TV3/RUN01: script mới là khung; cần triển khai trước khi chạy demo.')


if __name__ == '__main__':
    main()
