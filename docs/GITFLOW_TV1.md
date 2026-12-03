# GitFlow TV1 — sáu nhánh và hướng dẫn thao tác chi tiết

Hướng dẫn cập nhật sau yêu cầu chia rõ từng phần, thay cho bản bốn nhánh trước. Kiểm tra thực tế: develop ở bccd04e, origin/develop ở a690e7e, local ahead 2; index rỗng, chưa có stash hoặc các nhánh hướng dẫn này. Code đã kiểm chứng 235 test/bảy ca HTTP trong venv mới; lần này chỉ viết lại quy trình và mô phỏng trên bản sao, không commit/push/merge trong repo thật.

Sáu PR làm lần lượt: M03 đã có commit → code kiểm chứng/đóng gói → kế hoạch → báo cáo/hướng dẫn → bằng chứng → dọn tệp. Chỉ báo nhóm kéo phiên bản bàn giao sau khi đủ sáu PR đã merge. Mỗi phần còn lại có một commit riêng, không stage chồng tệp; JSON phạm vi ở [COMMIT_TV1_SAU_DONG_BO_0312.json](COMMIT_TV1_SAU_DONG_BO_0312.json).

## Quy tắc dùng cho mọi bước

- Chạy từng lệnh. Có lỗi thì dừng tại lệnh đó; không dán chạy phần tiếp theo.
- Sau mỗi push, mở GitHub tạo PR với base develop, compare đúng nhánh vừa push. Chờ Merged rồi mới chạy nhánh tiếp theo.
- Chọn Create a merge commit / Merge pull request. PR M03 cần giữ lịch sử local để pull --ff-only tiếp theo chạy được; không chọn Squash hoặc Rebase trong chuỗi này.
- Giữ một Terminal PowerShell để biến $tv1Wip không mất. Chỉ stash apply một lần ở bước 2; stash được giữ làm dự phòng.
- Các tệp M/D/?? chưa tới lượt vẫn ở working tree là bình thường. Danh sách stage của các nhánh tách rời nhau.

## 1. Nhánh hồ sơ M03 đã có commit

```powershell
Set-Location -LiteralPath 'D:\Thực hành tích hợp hệ thống\Bài tập lơn nhập môn tích hợp hệ thống'
git status --short --branch
git diff --cached --name-only
```

Đúng trạng thái là develop ahead 2 và lệnh cached diff rỗng. Lưu tạm phần chưa commit, tạo nhánh cho lịch sử đã có:

```powershell
git stash push -u -m "TV1: lưu toàn bộ phần chưa commit trước khi chia nhánh"
$tv1Wip = (git rev-parse 'stash@{0}').Trim()
git switch -c docs/tv1-chot-baseline-m03
git push -u origin docs/tv1-chot-baseline-m03
```

Nhánh này đã có commit M03 nên không chạy git commit thêm. File tạm biến mất khỏi Changes vì nằm trong stash, không bị xóa mất; bước 2 sẽ khôi phục.

PR #1 của chuỗi này: base=develop, compare=docs/tv1-chot-baseline-m03. Tiêu đề `docs(m03): hoàn thiện hồ sơ baseline và tiến độ`. Merge xong mới làm bước 2.

## 2. Công cụ kiểm chứng và đóng gói

Nhánh `fix/tv1-kiem-chung-va-dong-goi`.

```powershell
git switch develop
git pull --ff-only origin develop
git switch -c fix/tv1-kiem-chung-va-dong-goi
git status
git stash apply $tv1Wip
```

Stage đúng phần này và xem danh sách trước khi commit:

```powershell
git add -A -- tools/delivery_contract.py tools/verify_tv1_delivery.py tools/verify_package.py tools/package_submission.py tests/test_tv1_delivery.py tests/test_verify_package.py tests/test_package_submission.py tests/p2p_support.py tests/test_e2e_hub_exth.py
git --no-pager diff --cached --stat
```

Kiểm tra xong, commit và đẩy nhánh:

```powershell
git commit -m "fix(pack01): kiểm chứng Hub4 và đối chiếu đầy đủ bằng chứng trong gói"
git push -u origin fix/tv1-kiem-chung-va-dong-goi
```

Tạo PR: **base=develop**, **compare=fix/tv1-kiem-chung-va-dong-goi**. Tiêu đề dùng nội dung commit ở trên. Chờ PR hiện **Merged** rồi mới chuyển sang bước 3.

## 3. Kế hoạch và tiến độ

Nhánh `docs/tv1-cap-nhat-ke-hoach-tien-do`.

```powershell
git switch develop
git pull --ff-only origin develop
git switch -c docs/tv1-cap-nhat-ke-hoach-tien-do
```

Stage đúng phần này và xem danh sách trước khi commit:

```powershell
git add -A -- plan scripts/analyze_plan.py
git --no-pager diff --cached --stat
```

Kiểm tra xong, commit và đẩy nhánh:

```powershell
git commit -m "refactor(plan): đồng bộ tiến độ và theo dõi nhiệm vụ sau tích hợp"
git push -u origin docs/tv1-cap-nhat-ke-hoach-tien-do
```

Tạo PR: **base=develop**, **compare=docs/tv1-cap-nhat-ke-hoach-tien-do**. Tiêu đề dùng nội dung commit ở trên. Chờ PR hiện **Merged** rồi mới chuyển sang bước 4.

## 4. Báo cáo, API contract và hướng dẫn

Nhánh `docs/tv1-cap-nhat-bao-cao-huong-dan`.

```powershell
git switch develop
git pull --ff-only origin develop
git switch -c docs/tv1-cap-nhat-bao-cao-huong-dan
```

Stage đúng phần này và xem danh sách trước khi commit:

```powershell
git add -A -- README.md docs report common/README.md hub/README.md runtime/README.md services/academic/README.md services/finance/README.md services/notification/README.md scripts/README.md tests/README.md ':(exclude,glob)**/.gitkeep'
git --no-pager diff --cached --stat
```

Kiểm tra xong, commit và đẩy nhánh:

```powershell
git commit -m "docs(tv1): thống nhất contract, báo cáo và hướng dẫn bàn giao"
git push -u origin docs/tv1-cap-nhat-bao-cao-huong-dan
```

Tạo PR: **base=develop**, **compare=docs/tv1-cap-nhat-bao-cao-huong-dan**. Tiêu đề dùng nội dung commit ở trên. Chờ PR hiện **Merged** rồi mới chuyển sang bước 5.

## 5. Bằng chứng kiểm thử và kiểm tra gói

Nhánh `test/tv1-bang-chung-kiem-thu`.

```powershell
git switch develop
git pull --ff-only origin develop
git switch -c test/tv1-bang-chung-kiem-thu
```

Stage đúng phần này và xem danh sách trước khi commit:

```powershell
git add -A -- evidence ':(exclude,glob)**/.gitkeep'
git --no-pager diff --cached --stat
```

Kiểm tra xong, commit và đẩy nhánh:

```powershell
git commit -m "test(tv1): lưu bằng chứng rà soát, Hub4 và kiểm tra gói giải nén"
git push -u origin test/tv1-bang-chung-kiem-thu
```

Tạo PR: **base=develop**, **compare=test/tv1-bang-chung-kiem-thu**. Tiêu đề dùng nội dung commit ở trên. Chờ PR hiện **Merged** rồi mới chuyển sang bước 6.

## 6. Dọn tệp giữ chỗ

Nhánh `chore/don-tep-giu-cho`.

```powershell
git switch develop
git pull --ff-only origin develop
git switch -c chore/don-tep-giu-cho
```

Stage đúng phần này và xem danh sách trước khi commit:

```powershell
git add -u -- common/.gitkeep data/.gitkeep docs/diagrams/.gitkeep evidence/.gitkeep hub/.gitkeep postman/.gitkeep report/.gitkeep scripts/.gitkeep services/academic/.gitkeep services/finance/.gitkeep services/lms/.gitkeep services/notification/.gitkeep tests/.gitkeep
git --no-pager diff --cached --stat
```

Kiểm tra xong, commit và đẩy nhánh:

```powershell
git commit -m "chore: xóa các tệp giữ chỗ trong thư mục đã có nội dung"
git push -u origin chore/don-tep-giu-cho
```

Tạo PR: **base=develop**, **compare=chore/don-tep-giu-cho**. Tiêu đề dùng nội dung commit ở trên. Chờ PR hiện **Merged** rồi mới chuyển sang bước 7.

## 7. Cách tạo và merge từng PR trên GitHub

1. Mở repository của nhóm, chọn Pull requests → New pull request.
2. Chọn ô base ở bên trái là develop. Chọn ô compare bên phải là nhánh vừa push; tên ghi ngay sau từng bước ở trên.
3. Xem tab Files changed: chỉ có phạm vi nhánh đó. Nhánh đầu chứa commit M03 đã có; mỗi nhánh còn lại chỉ chứa một commit mới.
4. Chọn Create pull request. Nhập tiêu đề theo commit, mô tả ngắn nội dung và kiểm tra đã thực hiện, rồi Create pull request.
5. Chờ đủ điều kiện checks/review của repo nếu có. Kéo xuống khung merge, chọn Create a merge commit / Merge pull request, rồi Confirm merge.
6. Chỉ khi PR hiển thị Merged mới quay về VS Code chạy khối nhánh tiếp theo. Không bắt buộc xóa nhánh sau merge.

Nếu trỏ nhầm main khi PR chưa merge, mở phần sửa PR và đổi base sang develop, xem lại Files changed trước khi merge. Nếu báo conflict, dừng để xử lý đúng tệp; không reset/clean/force để bỏ qua.

## 8. Đồng bộ sau sáu PR

```powershell
git switch develop
git pull --ff-only origin develop
git status
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe scripts/check_structure.py
```

Dự kiến up to date và working tree clean nếu không có chỉnh sửa mới. Stash dự phòng vẫn được giữ. Nếu đổi Terminal giữa chừng, dùng git stash list để tìm đúng stash TV1 và gán lại $tv1Wip bằng SHA của stash đó; không tự apply thêm sau bước 2.
