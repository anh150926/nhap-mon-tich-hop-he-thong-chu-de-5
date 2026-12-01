# Tách nhánh và commit TV1 theo mã việc trong kế hoạch

**Lưu ý phiên bản:** tám gói trong hướng dẫn bên dưới đã merge vào develop. Đây là lịch sử bàn giao đầu, không phải lệnh tạo lại nhánh cho các thay đổi hiện tại. Baseline mới thuộc nhánh `feature/e2ep-kiem-thu-p2p`, nền develop 506876d; xem [bàn giao TV1 hiện tại](BAN_GIAO_TV1_20261201.md). Gói mới chưa commit/push. Phạm vi lệnh hiện tại ở [COMMIT_TV1_HIEN_TAI.md](COMMIT_TV1_HIEN_TAI.md); không chạy lại tám khối cũ cho gói mới.

Phần lịch sử dưới đây áp dụng cho thời điểm đầu: feature/tv1-foundation chưa có commit riêng, HEAD và develop cùng e6dbcbd, index trống. Đây là hướng dẫn thao tác; chưa tạo commit, push hoặc merge. Nhánh foundation hiện giữ toàn bộ bản nháp đang sửa, không phải nhánh để gộp tất cả vào một PR nữa.

Mỗi mã việc có một nhánh/topic và một commit rõ phạm vi. Các nhánh bắt đầu từ develop sau khi PR đầu vào đã merge, rồi tạo PR trở lại develop theo [GitFlow](https://nvie.com/posts/a-successful-git-branching-model/). Scope Conventional Commit dùng mã việc, ví dụ feat(aca01): ...; không viết “hoàn thành nghiệm thu” khi còn chờ reviewer/dịch vụ thật.

Tên nhánh dùng tiếng Việt không dấu, ngăn cách bằng dấu gạch nối; giữ mã việc để tra kế hoạch. Nội dung commit dùng tiếng Việt có dấu, giữ tiền tố docs/feat/test và mã việc để biết loại thay đổi.

## 1. Quy tắc thao tác trong thư mục hiện tại

Các nhóm tệp dưới đây tách rời nhau, đã đối chiếu với toàn bộ thay đổi hiện có. Trong lúc làm từng nhánh, git status vẫn còn M/?? của những nhóm chưa tới lượt là bình thường; chỉ stage đúng danh sách của nhánh đang làm. Không dùng git add . hoặc git add docs/ cho bước đầu vì sẽ kéo cả những việc khác vào commit.

Sau MỖI git push: tạo PR base=develop, compare=nhánh vừa push, nhận review/merge trên GitHub rồi mới chạy khối nhánh tiếp theo. Các khối không phải một script để dán chạy nối tiếp trước khi PR trước merge. git switch develop và pull ở đầu khối tiếp theo sẽ nhận các prerequisite đã merge.

Nếu switch/pull báo xung đột do thay đổi cục bộ/remote, dừng để xử lý đúng tệp; không reset/clean hoặc force push để bỏ qua. Hướng dẫn dùng đúng trạng thái hiện tại; nếu đã commit vào foundation, cần đối chiếu lại trước khi dùng các khối.

```powershell
Set-Location -LiteralPath 'D:\Thực hành tích hợp hệ thống\Bài tập lơn nhập môn tích hợp hệ thống'
git status --short --branch
git diff --cached --name-only
git diff --check
```

Danh sách máy đọc được và phạm vi chính xác: COMMIT_GROUPS_TV1.json. Test P2P và Hub đã tách thành test_p2p_client.py/test_hub_client.py để mỗi feature mang test riêng.

| Thứ tự | Mã việc | Nhánh |
|---:|---|---|
| 1 | API01 | `feature/api01-hop-dong-api` |
| 2 | CFG01 | `feature/cfg01-cau-hinh-dung-chung` |
| 3 | ACA01 | `feature/aca01-dang-ky-hoc-phan` |
| 4 | P2P01 | `feature/p2p01-ket-noi-lms-finance` |
| 5 | CLI01 | `feature/cli01-gui-su-kien-qua-hub` |
| 6 | REP01 | `feature/rep01-bao-cao-va-so-do-p2p` |
| 7 | E2EP — chuẩn bị | `feature/e2ep-chuan-bi-kiem-thu-p2p` |
| 8 | Bàn giao/tiến độ chung | `docs/cap-nhat-ke-hoach-va-ban-giao` |

## 2. API01 — feature/api01-hop-dong-api

Contract/mẫu JSON là bản chờ review; TV3 review chính, TV2 xác nhận phía Hub/LMS.

```powershell
git switch develop
git pull --ff-only origin develop
git switch -c feature/api01-hop-dong-api
git add -- docs/API_CONTRACT.md data/examples
git diff --cached --stat
git commit -m "docs(api01): bổ sung đặc tả API và dữ liệu mẫu"
git push -u origin feature/api01-hop-dong-api
```

Tạo PR về develop từ `feature/api01-hop-dong-api`. Chờ PR này merge trước khi chuyển sang khối tiếp theo; các tệp chưa tới lượt vẫn để nguyên trong working tree.

## 3. CFG01 — feature/cfg01-cau-hinh-dung-chung

Sau khi API01 merge. Bao gồm logger cục bộ và helper env, không thay runner TV3.

```powershell
git switch develop
git pull --ff-only origin develop
git switch -c feature/cfg01-cau-hinh-dung-chung
./.venv/Scripts/python.exe -m pytest tests/test_common.py -q
git add -- .env.example common tests/test_common.py
git diff --cached --stat
git commit -m "feat(cfg01): bổ sung cấu hình môi trường, ghi log và gửi HTTP"
git push -u origin feature/cfg01-cau-hinh-dung-chung
```

Tạo PR về develop từ `feature/cfg01-cau-hinh-dung-chung`. Chờ PR này merge trước khi chuyển sang khối tiếp theo; các tệp chưa tới lượt vẫn để nguyên trong working tree.

## 4. ACA01 — feature/aca01-dang-ky-hoc-phan

Sau CFG01. Chưa yêu cầu baseline SUCCESS; test nghiệp vụ dùng dispatcher riêng, integration client đến ở các PR sau.

```powershell
git switch develop
git pull --ff-only origin develop
git switch -c feature/aca01-dang-ky-hoc-phan
./.venv/Scripts/python.exe -m pytest tests/test_academic.py -q
git add -- services/academic/__init__.py services/academic/app.py services/academic/repository.py services/academic/schemas.py services/academic/README.md tests/test_academic.py
git diff --cached --stat
git commit -m "feat(aca01): xử lý đăng ký học phần và lưu trạng thái tích hợp"
git push -u origin feature/aca01-dang-ky-hoc-phan
```

Tạo PR về develop từ `feature/aca01-dang-ky-hoc-phan`. Chờ PR này merge trước khi chuyển sang khối tiếp theo; các tệp chưa tới lượt vẫn để nguyên trong working tree.

## 5. P2P01 — feature/p2p01-ket-noi-lms-finance

Sau ACA01 vì client dùng canonical-event schema tại Academic. Code/unit có sẵn; nghiệm thu P2P01 còn chờ Finance thật.

```powershell
git switch develop
git pull --ff-only origin develop
git switch -c feature/p2p01-ket-noi-lms-finance
./.venv/Scripts/python.exe -m pytest tests/test_p2p_client.py -q
git add -- services/academic/p2p_client.py tests/test_p2p_client.py
git diff --cached --stat
git commit -m "feat(p2p01): kết nối trực tiếp Academic với LMS và Finance"
git push -u origin feature/p2p01-ket-noi-lms-finance
```

Tạo PR về develop từ `feature/p2p01-ket-noi-lms-finance`. Chờ PR này merge trước khi chuyển sang khối tiếp theo; các tệp chưa tới lượt vẫn để nguyên trong working tree.

## 6. CLI01 — feature/cli01-gui-su-kien-qua-hub

Sau ACA01/CFG01. Có thể song song P2P01 khi các PR đầu vào đã merge; hướng dẫn này đi tuần tự cho dễ thao tác.

```powershell
git switch develop
git pull --ff-only origin develop
git switch -c feature/cli01-gui-su-kien-qua-hub
./.venv/Scripts/python.exe -m pytest tests/test_hub_client.py -q
git add -- services/academic/hub_client.py tests/test_hub_client.py
git diff --cached --stat
git commit -m "feat(cli01): gửi sự kiện đăng ký học phần qua Hub"
git push -u origin feature/cli01-gui-su-kien-qua-hub
```

Tạo PR về develop từ `feature/cli01-gui-su-kien-qua-hub`. Chờ PR này merge trước khi chuyển sang khối tiếp theo; các tệp chưa tới lượt vẫn để nguyên trong working tree.

## 7. REP01 — feature/rep01-bao-cao-va-so-do-p2p

Commit phần chuẩn bị 2,5/3 giờ dự kiến. Sơ đồ bốn app là thiết kế; chốt cuối sau EXTP/CMP01 và review.

```powershell
git switch develop
git pull --ff-only origin develop
git switch -c feature/rep01-bao-cao-va-so-do-p2p
git add -- report/chapters/01_bai_toan.md report/chapters/02_co_so_ly_thuyet.md report/contributions/p2p_implementation.md docs/diagrams
git diff --cached --stat
git commit -m "docs(rep01): bổ sung chương 1, chương 2 và sơ đồ tích hợp P2P"
git push -u origin feature/rep01-bao-cao-va-so-do-p2p
```

Tạo PR về develop từ `feature/rep01-bao-cao-va-so-do-p2p`. Chờ PR này merge trước khi chuyển sang khối tiếp theo; các tệp chưa tới lượt vẫn để nguyên trong working tree.

## 8. E2EP — chuẩn bị — feature/e2ep-chuan-bi-kiem-thu-p2p

Sau P2P01/CLI01. HTTP smoke và contract tests là sản phẩm chuẩn bị, không đánh dấu E2EP/TC-01 đạt khi chưa có Finance/fixture đủ.

```powershell
git switch develop
git pull --ff-only origin develop
git switch -c feature/e2ep-chuan-bi-kiem-thu-p2p
./.venv/Scripts/python.exe -m pytest tests/test_academic_http.py tests/test_handoff_contract.py -q
git add -- tests/test_academic_http.py tests/test_handoff_contract.py postman/README.md postman/p2p.postman_collection.json
git diff --cached --stat
git commit -m "test(e2ep): bổ sung kiểm tra API và kịch bản chạy thử P2P"
git push -u origin feature/e2ep-chuan-bi-kiem-thu-p2p
```

Tạo PR về develop từ `feature/e2ep-chuan-bi-kiem-thu-p2p`. Chờ PR này merge trước khi chuyển sang khối tiếp theo; các tệp chưa tới lượt vẫn để nguyên trong working tree.

## 9. Bàn giao/tiến độ chung — docs/cap-nhat-ke-hoach-va-ban-giao

Sau các nhánh trước. Bàn giao support chung, không tạo thêm mã việc hoặc tăng giờ. Dùng snapshot bằng chứng và trạng thái review đúng thực tế.

```powershell
git switch develop
git pull --ff-only origin develop
git switch -c docs/cap-nhat-ke-hoach-va-ban-giao
./.venv/Scripts/python.exe -m pytest -q
git add -- README.md tests/README.md docs/BAN_GIAO_TV1_20261201.md docs/BO_SUNG_TV2.md docs/BO_SUNG_TV3.md docs/GITFLOW_TV1.md docs/HUONG_DAN_GHEP_NOI.md docs/TIEN_DO_TV1_20261201.md docs/CAU_TRUC_DU_AN.md docs/HUONG_DAN_BAT_DAU.md docs/PROJECT_STRUCTURE.json docs/COMMIT_GROUPS_TV1.json docs/review plan/IMPLEMENTATION_PLAN.csv plan/IMPLEMENTATION_PLAN.md plan/IMPLEMENTATION_PLAN.xlsx evidence/academic_core_20261201 evidence/integration_review_20261201
git diff --cached --stat
git commit -m "docs(plan): cập nhật tiến độ, bằng chứng kiểm thử và hướng dẫn ghép nối"
git push -u origin docs/cap-nhat-ke-hoach-va-ban-giao
```

Tạo PR về develop từ `docs/cap-nhat-ke-hoach-va-ban-giao`. Chờ PR này merge trước khi chuyển sang khối tiếp theo; các tệp chưa tới lượt vẫn để nguyên trong working tree.

## 10. Các nhánh chỉ tạo khi đủ đầu vào

| Mã | Nhánh dự kiến | Điều kiện |
|---|---|---|
| EXTP | feature/extp-mo-rong-thong-bao | E2EP đạt/snapshot đã lưu và NOT01 có service thật |
| FAILP | test/failp-mat-ket-noi-finance | EXTP và fixture E2E đủ, có bốn ứng dụng |
| PACK01 | chore/pack01-dong-goi-bai-nop | Báo cáo cuối và cài sạch M05 đủ |
| SUB01 | Chỉ ghi xác nhận sau khi nộp thật | M06 và đúng hạn/kênh đã xác nhận |

Không tạo commit giả cho các việc chưa làm, không tự xác nhận ADM01/M01/API01 đã được cả nhóm chốt. E2EP hiện chỉ có phần chuẩn bị; tên nhánh/test commit không thay điều kiện nghiệm thu.

Mẫu tạo nhánh công việc sau khi đầu vào đã merge và working tree phù hợp:

```powershell
git switch develop
git pull --ff-only origin develop
git switch -c feature/ma-viec-noi-dung
```

Nhánh docs/cap-nhat-ke-hoach-va-ban-giao dùng quy ước docs/ của nhóm cho phần bàn giao chung; vẫn từ develop và PR trở lại develop. Không cần release/hotfix hoặc đưa feature trực tiếp vào main ở giai đoạn này.
