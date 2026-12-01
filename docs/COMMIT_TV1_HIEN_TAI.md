# Commit v? merge g?i TV1 hi?n t?i

H??ng d?n kh?p tr?ng th?i ki?m tra ng?y 01/12/2026: nh?nh `feature/e2ep-kiem-thu-p2p` c?ng m?c `develop` 506876d, ch?a c? commit ri?ng, ch?a publish v? index tr?ng. Ch?a th?c hi?n add, commit, ??i nh?nh, push ho?c merge thay ng??i d?ng. T?m nh?nh TV1 c? ?? merge; kh?ng t?o l?i c?c nh?nh ??.

Chia th?nh ba nh?nh theo ph?m vi t?p hi?n t?i. P2P01/EXTP/FAILP/E2EP d?ng chung Academic client, b? ch?y ki?m th? v? collection Postman n?n ?i chung nh?nh. PACK01 ch? chu?n b? c?ng c? ??ng g?i nh?p, ch?a x?c nh?n ho?n th?nh ??ng g?i cu?i. Nh?nh t?i li?u ch?a REP01, k? ho?ch, k?t qu? ch?y v? b?n giao.

Ch?y t?ng kh?i, ??c staged diff tr??c khi commit. Sau m?i push, merge PR v?o **develop** r?i m?i ch?y kh?i ti?p theo. C?c t?p M/?? ch?a t?i l??t v?n n?m trong th? m?c l?m vi?c l? b?nh th??ng. N?u switch/pull b?o l?i ho?c xung ??t, d?ng ? ??; kh?ng ch?y c?c l?nh ti?p theo ho?c d?ng reset/clean/force ?? b? qua.

## 0. Ki?m tra th? m?c v? nh?nh

```powershell
Set-Location -LiteralPath 'D:\Th?c h?nh t?ch h?p h? th?ng\B?i t?p l?n nh?p m?n t?ch h?p h? th?ng'
git status --short --branch
git diff --cached --name-only
```

??u ra ph?i ?ang ? `feature/e2ep-kiem-thu-p2p`; l?nh cu?i kh?ng li?t k? t?p staged. N?u kh?c tr?ng th?i n?y, c?n ??i chi?u l?i tr??c khi d?ng h??ng d?n.

## 1. P2P, th?ng b?o v? ki?m th?

??i t?n nh?nh hi?n t?i ?? ph?n ?nh ??y ?? ph?m vi; thao t?c n?y gi? nguy?n c?c thay ??i ch?a commit.

```powershell
git branch -m feature/p2p-thong-bao-va-kiem-thu
git add -- services/academic/app.py services/academic/p2p_client.py tests/p2p_support.py tests/run_p2p_baseline.py tests/test_e2e_p2p.py tests/test_e2e_p2p_extension.py tests/test_p2p_client.py tests/test_p2p_runner.py postman/p2p.postman_collection.json evidence/baseline_3app/p2p/20261201_tv1
git --no-pager diff --cached --stat
git commit -m "feat(p2p): tích hợp thông báo và kiểm thử luồng đăng ký"
git push -u origin feature/p2p-thong-bao-va-kiem-thu
```

T?o v? merge PR: **base=develop**, **compare=feature/p2p-thong-bao-va-kiem-thu**. Ch? PR b?o Merged tr??c b??c 2.

Baseline g?c n?m trong commit n?y ?? c?ng c? so s?nh tr??c?sau c? ?? ??u v?o ngay khi nh?nh ???c gh?p.

## 2. C?ng c? ??ng g?i nh?p PACK01

```powershell
git switch develop
git pull --ff-only origin develop
git switch -c feature/pack01-dong-goi-nhap
git add -- tools tests/test_package_submission.py
git --no-pager diff --cached --stat
git commit -m "build(pack01): bổ sung công cụ đóng gói nháp và kiểm tra tính toàn vẹn"
git push -u origin feature/pack01-dong-goi-nhap
```

T?o v? merge PR: **base=develop**, **compare=feature/pack01-dong-goi-nhap**. Ch? PR b?o Merged tr??c b??c 3.

## 3. B?o c?o, b?ng ch?ng, k? ho?ch v? b?n giao

```powershell
git switch develop
git pull --ff-only origin develop
git switch -c docs/tv1-bao-cao-va-ban-giao
git add -- README.md docs plan report services/academic/README.md postman/README.md tests/README.md evidence/TC-01 evidence/TC-03 evidence/TC-06 evidence/TC-09/p2p evidence/baseline_3app/p2p/README.md evidence/review_tv1_20261201 evidence/p2p_extension evidence/packaging_preparation evidence/tv1_final_review
git --no-pager diff --cached --stat
git commit -m "docs(tv1): cập nhật báo cáo, bằng chứng và tiến độ bàn giao"
git push -u origin docs/tv1-bao-cao-va-ban-giao
```

T?o v? merge PR: **base=develop**, **compare=docs/tv1-bao-cao-va-ban-giao**.

## 4. Thao t?c merge tr?n GitHub cho t?ng nh?nh

1. M? repository ? Pull requests ? New pull request.
2. Ch?n base `develop`, compare l? nh?nh v?a push; ki?m tra l?i tr??c khi t?o PR.
3. Ch?n Create pull request, ghi ph?m vi v? k?t qu? ki?m th? ph? h?p. N?u d? ?n y?u c?u review/check, ch? ?? ?i?u ki?n.
4. Ch?n Merge pull request ? Confirm merge. Ch? chuy?n sang b??c nh?nh ti?p theo sau khi PR hi?n Merged. N?u GitHub b?o conflict, x? l? xung ??t tr??c khi merge.

Lu?ng nh?n code l? `feature/...` ho?c `docs/...` ? `develop`. Kh?ng ch?n base `main` trong ba PR n?y. N?u PR ?ang m? tr? nh?m main: ch?nh base v? develop trong ph?n s?a PR, xem l?i Files changed r?i m?i merge.

## 5. ??ng b? sau PR cu?i

```powershell
git switch develop
git pull --ff-only origin develop
git status
.\.venv\Scripts\python.exe -m pytest -q
```

Sau khi ?? ba nh?m ?? commit v? merge, working tree d? ki?n s?ch n?u kh?ng c? thay ??i m?i. L?n ki?m tra to?n g?i tr??c commit ??t 162 tests; ch?y l?i sau merge ?? ki?m tra phi?n b?n develop nh?n ???c. Hai th?nh vi?n c?n l?i c? th? c?p nh?t develop b?ng `git switch develop` r?i `git pull --ff-only origin develop` khi th? m?c l?m vi?c c?a h? cho ph?p chuy?n nh?nh.

[COMMIT_GROUPS_TV1_CURRENT.json](COMMIT_GROUPS_TV1_CURRENT.json) l?u ph?m vi t?p t?ng nh?m ?? ??i chi?u. Tr??ng branch c?p cao ghi nh?nh l?c ki?m k?, c?n branch trong t?ng group l? nh?nh ??ch theo h??ng d?n n?y. Nh?ng d? ki?n nh?nh/hash trong t?i li?u b?n giao v? b?ng ch?ng c? m? t? th?i ?i?m ch?y, kh?ng thay ??i l?ch s? b?ng ch?ng theo t?n nh?nh m?i.
