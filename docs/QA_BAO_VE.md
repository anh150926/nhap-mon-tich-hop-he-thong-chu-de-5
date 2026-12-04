# Chuẩn bị bảo vệ — Chủ đề 05 (QA01)

**Chủ trì:** TV2 (`QA01`, reviewer: TV1); cả nhóm luyện tập và xác nhận kết quả thực tế ở mốc `M06`.
**Trạng thái:** Đã cập nhật khớp mã nguồn và bằng chứng mới nhất trên `develop` (`E2EP`/`E2EH`, `EXTP`/`EXTH`, `FAILP`/`FAILH`, `DUP01`, `CMP01`, `ENV01`, `REP02`); chưa đánh dấu hoàn tất `M06` cho tới khi cả 3 thành viên tự chạy demo và giải thích chéo xong.

**Review TV1 ngày 04/12:** Đã nhận và review phần tài liệu QA01 do TV2 bàn giao; xem [kết quả review và kiểm chứng](REVIEW_QA01_TV1_20261204.md). Việc đọc code/chạy test theo ủy quyền TV1 không thay lượt tự luyện của từng thành viên; bảng M06 cuối tài liệu giữ trạng thái thực tế.

---

## 1. Giải thích một đăng ký đi qua P2P và Hub; mapping nằm ở đâu?

- **Luồng chung tại `Academic` (cổng `8001`):** Client gửi `POST /registrations` (`student_id`, `course_code`, `semester`). `Academic` kiểm tra danh mục riêng (`students`, `courses`, `semesters`), sinh `registration_id` và `event_id` (UUID), lưu bản ghi trạng thái `PENDING` vào `academic.db` bằng transaction `BEGIN IMMEDIATE` rồi mới điều phối tích hợp.
- **Nhánh P2P (`ARCH=P2P`):** `Academic` gọi `services/academic/p2p_client.py` để gửi HTTP trực tiếp và tuần tự tới từng dịch vụ đích (`LMS:8002`, `Finance:8003`, và khi `ENABLE_NOTIFICATION=1` là `Notification:8004`).
  - **Coupling & Mapping:** Gắn kết chặt — **mapping nằm ở ứng dụng nguồn (`Academic`)**. Chính `p2p_client.py` giữ cấu hình URL và tự biến đổi dữ liệu sang schema riêng từng đích (`learner_code`/`class_id` cho LMS, `payer_id`/`course_ref` cho Finance, `recipient`/`channel`/`content` cho Notification).
- **Nhánh Hub-and-Spoke (`ARCH=HUB`):** `Academic` gọi `services/academic/hub_client.py` gửi **một sự kiện chuẩn (`COURSE_REGISTERED`)** duy nhất tới `Integration Hub` (cổng `8000`, `POST /events/register`, timeout mặc định `8s`). `Hub` đọc `hub/routes.json`, gọi tuần tự từng đích (timeout mặc định `2s/đích`), kiểm tra ACK, ghi log điều phối tập trung (`hub/logger.py`, `hub_logs.db`) và trả kết quả tổng hợp về `Academic`. Các giá trị timeout thay đổi qua cấu hình; thời gian chờ Hub phải đủ ngân sách cho các đích.
  - **Coupling & Mapping:** Gắn kết lỏng — **mapping nằm tập trung ở `Integration Hub`** trong `hub/transformers.py` (`map_lms_payload`, `map_finance_payload`, `map_notification_payload`). `Academic` chỉ biết duy nhất `HUB_URL`.

---

## 2. Vì sao demo một nguồn có P2P 2/3 quan hệ, Hub 3/4? Phân biệt với mô hình đủ cặp.

- **Trong bài toán demo hiện tại (1 nguồn phát — `Academic` gửi một chiều tới $N-1$ đích; không cộng Caller, `/health`, `GET` đối soát hay response):**
  - **Baseline 3 ứng dụng (`Academic`, `LMS`, `Finance`):** P2P có **2** quan hệ (`Academic → LMS`, `Academic → Finance`); Hub có **3** quan hệ (`Academic → Hub`, `Hub → LMS`, `Hub → Finance`).
  - **Mở rộng 4 ứng dụng (thêm `Notification`):** P2P có **3** quan hệ ($N-1$); Hub có **4** quan hệ ($N$).
  - *Kết luận trung thực:* Ở mô hình 1 nguồn phát quy mô nhỏ, Hub **không** giảm số quan hệ tích hợp và không tự động nhanh hơn P2P (vì thêm 1 bước trung gian). Giá trị của Hub trong demo nằm ở **tách rời phụ thuộc (decoupling)** — `Academic` không phải sửa code khi thêm đích — và **tập trung hóa** định tuyến, ánh xạ, ghi log.
- **Trong mô hình đủ cặp (Full Mesh — mọi ứng dụng đều giao tiếp với nhau):**
  - **P2P:** Số kết nối tăng theo bậc hai $\frac{N(N-1)}{2}$ cặp vô hướng (hoặc $N(N-1)$ kênh có hướng). Ví dụ: 4 ứng dụng = 6 cặp; 10 ứng dụng = 45 cặp.
  - **Hub-and-Spoke:** Nếu đếm một liên kết hai chiều như một kênh, có $N$ kênh ứng dụng–Hub; nếu tách riêng từng chiều gửi/nhận thì có $2N$ cạnh có hướng. Cần dùng cùng quy ước khi so với full mesh. Mô hình này tăng tuyến tính; demo một nguồn vẫn đếm $N$ cạnh gọi theo luồng đã nêu, không dùng $2N$ thay cho kết quả demo.

---

## 3. Ai tính học phí? `Notification` xác nhận điều gì?

- **Tính học phí:** Hoàn toàn do **`Finance` (`8003`)** tự tra đơn giá theo học phần/kỳ học và nhân với `credits` để tính ra `amount` (VND). `Academic` và `Integration Hub` **không** truyền `amount` hay `unit_price` để ép kết quả.
- **Vai trò của `Notification` (`8004`):** Chỉ ghi nhận sự kiện đăng ký học phần ở chế độ mô phỏng (`channel="mock"`, `status="SIMULATED"`) vào `notification.db`. Dịch vụ này **không** gửi email/SMS thật và **không** xác nhận hóa đơn bên `Finance` đã tạo thành công.

---

## 4. `Finance` lỗi thì dữ liệu nào đã lưu, `PARTIAL` nghĩa là gì và bật lại có tự gửi bù không?

- **Dữ liệu khi `Finance` dừng (đã kiểm chứng trên cả P2P 4 app — `TC-06` và Hub 4 app — `TC-07`, bằng chứng tại `evidence/TC-06/`, `evidence/TC-07/` và `tests/test_e2e_hub_failh.py`):**
  1. **`Academic` (`academic.db`):** Đã lưu bản ghi đăng ký ngay từ bước `PENDING`, sau đó cập nhật `integration_status = "PARTIAL"` kèm mảng `deliveries` (`lms: SUCCESS`, `finance: FAILED`, `notification: SUCCESS`). Lỗi Finance có thể là `CONNECTION_ERROR` hoặc `TIMEOUT`; riêng response đã lưu tại `evidence/TC-07/response.json` ghi `TIMEOUT`.
  2. **`LMS` (`lms.db`):** Đã ghi danh thành công (`status = "ENROLLED"`, `201`), giữ đúng `registration_id` và `event_id`.
  3. **`Finance` (`finance.db`):** Không có hóa đơn nào được tạo.
  4. **`Notification` (`notification.db`):** Đã lưu thông báo `SIMULATED` (`201`) với đúng 2 ID nối dữ liệu.
  5. **`Integration Hub` (`hub_logs.db`, riêng `TC-07`):** Ghi nhận đủ 3 bản ghi delivery tương ứng (`lms: SUCCESS`, `finance: FAILED`, `notification: SUCCESS`).
- **Ý nghĩa của `PARTIAL`:** Có ít nhất 1 đích thành công và ít nhất 1 đích thất bại trong cùng một đăng ký. Hệ thống trả HTTP **`200`** (phân biệt với `201` khi `SUCCESS` toàn bộ và `502`/`503` khi `FAILED` toàn bộ) và **không rollback phân tán** các đích đã thành công.
- **Giới hạn khôi phục:** Khi khởi động lại `Finance`, bảng hóa đơn vẫn **không tự có** bản ghi bị thiếu (hệ thống không có hàng đợi bền vững hay cơ chế tự gửi bù). Nếu client gửi lại đúng `POST /registrations` cũ, `Academic` trả **`409 REGISTRATION_EXISTS`** để tránh trùng nghiệp vụ, không tự phát lại sự kiện.

---

## 5. `Hub` dừng ảnh hưởng luồng nào; `/health` các ứng dụng đích ra sao?

- **Ảnh hưởng khi `Integration Hub` dừng (`TC-05` — bằng chứng tại `evidence/TC-05/` và `tests/test_e2e_hub_failh.py`):**
  - Toàn bộ luồng tích hợp của nhánh **Hub-and-Spoke (`ARCH=HUB`)** bị gián đoạn — thể hiện rõ nhược điểm **Single Point of Failure (SPOF — Điểm lỗi đơn)**.
  - Khi client gửi `POST /registrations` tới `Academic`: bản ghi vẫn được lưu ở `academic.db` rồi cập nhật `integration_status = "FAILED"`, trả HTTP **`503`** với `deliveries` báo lỗi `CONNECTION_ERROR` tại `target: "hub"`.
  - Không phát sinh bản ghi mới nào ở `LMS`, `Finance`, `Notification`; không ảnh hưởng dữ liệu cũ và không ảnh hưởng nhánh P2P.
- **Trạng thái `/health` của các ứng dụng đích:** `GET /health` của `Academic` (`8001`), `LMS` (`8002`), `Finance` (`8003`), `Notification` (`8004`) vẫn trả **`200 OK`** bình thường vì mỗi dịch vụ chạy tiến trình và SQLite độc lập. Khi bật lại `Hub`, hệ thống chỉ phục vụ các đăng ký mới, **không tự gửi bù** bản ghi đã `FAILED`.

---

## 6. Thêm `Notification` sửa tệp/config nào? Bằng chứng baseline/diff ở đâu?

- **P2P (`EXTP` — sửa trực tiếp ứng dụng nguồn `Academic`):**
  - Sửa 2 tệp backend trong `Academic`: `services/academic/p2p_client.py` (thêm ánh xạ và lời gọi `POST /notify`) và `services/academic/app.py` (mở cấu hình `ARCH=P2P` + `ENABLE_NOTIFICATION=1`).
  - `LMS`, `Finance`, `Notification` và event schema chung giữ nguyên.
- **Hub-and-Spoke (`EXTH` — không sửa một dòng nào ở `Academic`):**
  - Sửa 3 tệp tập trung tại Hub: `hub/routes.json` (thêm route `notification`), `hub/transformers.py` (thêm mapper dùng trường `notification_recipient` đã có sẵn từ baseline), và `hub/router.py` (kiểm tra ACK `notification_id`/`SIMULATED`).
  - Toàn bộ `Academic`, `LMS`, `Finance`, `Notification` giữ nguyên mã nguồn.
- **Bằng chứng đối chiếu:**
  - Baseline 3 app đóng băng: `evidence/baseline_3app/p2p/`, `evidence/baseline_3app/hub/`.
  - Bảng diff thực tế P2P vs Hub: [P2P_VS_HUB_CHANGE_DIFF.md](P2P_VS_HUB_CHANGE_DIFF.md).
  - Bằng chứng mở rộng 4 app: `evidence/TC-03/` (P2P4), `evidence/TC-04/` (Hub4) và đối soát 4 cấu hình tại `report/connection_counts.md`.

---

## 7. Chống nhận lặp ở đâu; vì sao không tự khẳng định `exactly-once`?

- **Chống nhận lặp ở 2 tầng độc lập:**
  1. **Tầng nguồn `Academic` (`TC-09`):** Khóa `UNIQUE(student_id, course_code, semester)` trong transaction `BEGIN IMMEDIATE`. Gửi trùng trả **`409 REGISTRATION_EXISTS`** kèm `registration_id` và `event_id` cũ, không gửi lại sang Hub/đích.
  2. **Tầng dịch vụ đích (`TC-08`, kiểm chứng qua `DUP01` ở cả 3 đích):** Dùng `UNIQUE(event_id)` và transaction `BEGIN IMMEDIATE` (LMS/Finance có thêm `UNIQUE(registration_id)`, Notification kiểm tra `registration_id` trong cùng transaction trước insert). Gửi lặp cùng `event_id` + cùng payload trả **`200`** (trả bản ghi cũ); trùng `event_id` khác payload hoặc trùng `registration_id` khác `event_id` trả **`409 EVENT_CONFLICT`**.
- **Vì sao không khẳng định `exactly-once`?**
  - Giao tiếp HTTP đồng bộ không có giao dịch phân tán (2PC) hay Outbox + Message Broker. Nếu rớt mạng/timeout xảy ra sau khi đích đã ghi DB nhưng trước khi trả response, nguồn sẽ ghi `TIMEOUT`/`FAILED` dù đích đã lưu; hơn nữa hệ thống **không tự retry `POST`**.
  - Vì vậy chỉ khẳng định đúng thực tế: **chống trùng nghiệp vụ tại nguồn + xử lý lũy đẳng (idempotent) tại đích**, không tuyên bố *exactly-once delivery*.

---

## 8. Checklist tập demo (áp dụng cho cả 3 thành viên trước mốc `M06`)

| Bước | Kịch bản demo | Cách chạy / Kiểm chứng nhanh | Kết quả bắt buộc phải giải thích được |
|---|---|---|---|
| 1 | Kiểm tra môi trường (`ENV01`) | Nếu cần xác minh cài sạch, tạo venv mới và cài `requirements.txt` theo [README](../README.md#41-cài-môi-trường); sau đó chạy `.\.venv\Scripts\python.exe -m pip check` và `.\.venv\Scripts\python.exe -m pytest -q` | `pip check` kiểm tương thích dependency đã cài; chỉ gọi là cài sạch khi có bằng chứng tạo/cài venv mới. Test đạt không thay lượt chạy của các thành viên khác. |
| 2 | Baseline 3 app: `P2P` vs `Hub` (`TC-01`, `TC-02`) | `.\.venv\Scripts\python.exe scripts/run_scenarios.py --profile both` | Cùng nghiệp vụ; trong mỗi đăng ký, các ứng dụng phải giữ khớp `registration_id` và `event_id` (các lượt chạy độc lập sinh UUID riêng). `Finance` tự tính tiền; P2P 2 quan hệ, Hub 3 quan hệ. |
| 3 | Mở rộng 4 app: `P2P4` vs `Hub4` (`TC-03`, `TC-04`) | `.\.venv\Scripts\python.exe scripts/run_scenarios.py --profile p2p_4app`; tiếp theo `.\.venv\Scripts\python.exe scripts/run_scenarios.py --profile hub_4app` | `Notification` trả `SIMULATED`; P2P phải sửa `Academic` (3 quan hệ), Hub chỉ sửa trong `hub/` (4 quan hệ). |
| 4 | Chống trùng & lũy đẳng (`TC-08`, `TC-09`) | Gửi lặp cùng `POST /registrations` (nhận `409`) và chạy `.\.venv\Scripts\python.exe -m pytest tests/test_idempotency.py -q` | Phân biệt chống trùng nghiệp vụ ở `Academic` (`409`) và idempotency theo `event_id` ở đích (`200` / `409`); suite DUP01 dùng TestClient trong tiến trình. |
| 5 | Ca lỗi một phần `Finance` dừng trong Hub4 (`TC-07`; đối chiếu P2P4 riêng tại `TC-06`) | `.\.venv\Scripts\python.exe -m pytest tests/test_e2e_hub_failh.py -k tc07 -q` | Test khởi động cụm thật và dừng riêng Finance; `Academic` trả `200`/`PARTIAL`; `LMS` & `Notification` vẫn lưu; bật lại `Finance` không tự gửi bù. Lệnh này không chạy ca P2P `TC-06`. |
| 5a | Ca Finance dừng trong P2P4 (`TC-06`) | `.\.venv\Scripts\python.exe -m pytest tests/test_e2e_p2p_extension.py::test_finance_down_still_delivers_lms_notification_and_no_auto_replay -q` | Cụm P2P4 thật; Finance lỗi không ngăn LMS/Notification; giữ PARTIAL, không rollback/phát lại sau khôi phục. |
| 6 | Ca lỗi điểm lỗi đơn `Hub` dừng (`TC-05`) | `.\.venv\Scripts\python.exe -m pytest tests/test_e2e_hub_failh.py -k tc05 -q` | Test khởi động cụm thật và dừng riêng Hub; `Academic` trả `503`/`FAILED` (`target: "hub"`); 3 đích vẫn `/health` `200 OK` và không phát sinh bản ghi mới. |
| 7 | Mở đối chiếu tài liệu & sơ đồ | Mở `docs/P2P_VS_HUB_CHANGE_DIFF.md`, `report/connection_counts.md` và 4 sơ đồ verified trong `docs/diagrams/` | Chỉ ra được đúng file đổi khi mở rộng và giới hạn kết luận của mô hình 1 nguồn phát. |

*(Lưu ý thao tác: Không chạy đồng thời nhiều cụm dùng chung cổng `8000–8004` hoặc chung file DB. Dừng cụm cũ trước khi chuyển cấu hình; chỉ reset DB demo sau khi đã dừng cụm và khi cần dữ liệu mới. Runner `stop` dừng cả cụm, không có tùy chọn dừng riêng Hub/Finance; dùng các test FAILH ở trên để tái hiện từng ca. Không reset thư mục evidence.)*

---

## 9. Phần tự chuẩn bị trả lời của từng thành viên

### 9.1. TV1 (nguồn chi tiết: [tv1_demo_qa.md](../report/contributions/tv1_demo_qa.md))
- **Trọng tâm chuyên sâu:** `Academic` (`ACA01`, `CLI01`), nhánh P2P 3 app & 4 app (`P2P01`, `E2EP`, `EXTP`), chống trùng `409` ở nguồn, bảng diff P2P, kiểm chứng gói nộp (`PACK01`).
- **Tóm tắt ý tự luyện đã bàn giao (10 câu trong `tv1_demo_qa.md`):**
  - Giải thích rõ luồng `Caller → Academic` (`PENDING`, 2 UUID), vì sao P2P có $N-1$ quan hệ (2/3) còn Hub có $N$ quan hệ (3/4) và không suy ra mạng đủ cặp.
  - Khẳng định `Finance` tự tính học phí, `Notification` chỉ ở mức `SIMULATED`, `TC-06` cho `PARTIAL` không rollback và bật lại `Finance` không tự gửi bù.
  - Cần tự giải thích phần ngoài module (kiến trúc Hub, `EXTH`, giới hạn `exactly-once`) và chạy kịch bản `scripts/run_scenarios.py` + `tools/verify_tv1_delivery.py`; kết quả kiểm công cụ không phải xác nhận TV1 đã hoàn thành buổi bảo vệ.

### 9.2. TV2 (chủ trì Hub, `LMS`, `EXTH`, `FAILH`, `ENV01`, `REP02`, `QA01`)
- **Trọng tâm chuyên sâu:**
  - `Integration Hub` (`hub/app.py`, `hub/router.py`, `hub/transformers.py`, `hub/routes.json`): kiểm tra sự kiện chuẩn `COURSE_REGISTERED`, định tuyến tuần tự, timeout `2s/đích`, kiểm tra ACK từng đích và gọi `hub/logger.py`.
  - `LMS` (`services/lms/`): ánh xạ `learner_code`/`class_id`, chống lặp theo `event_id`/`registration_id`.
  - Mở rộng `EXTH` (`TC-04`): chỉ sửa 3 tệp trong `hub/`, không chạm `Academic`, chứng minh giá trị decoupling.
  - Ca lỗi `FAILH` (`TC-05` SPOF trả `503/FAILED`, `TC-07` Partial trả `200/PARTIAL`, kiểm tra trạng thái sau khi bật lại dịch vụ không tự gửi bù) và môi trường cài sạch `ENV01`.
- **Phần ngoài module TV2 cần trình bày mạch lạc khi hội đồng hỏi chéo:**
  - **Nhánh P2P của TV1:** Giải thích được `p2p_client.py` gọi trực tiếp `LMS`/`Finance`/`Notification`, vì sao mở rộng P2P phải sửa 2 tệp trong `Academic` (`app.py`, `p2p_client.py`).
  - **Dịch vụ `Finance`, `Notification`, `hub/logger.py` & `CMP01` của TV3:** Giải thích được `Finance` tự tra bảng giá tính học phí theo `credits`, `Notification` ghi log `SIMULATED`, `hub_logs.db` lưu vết từng delivery, và cách `scripts/compare_results.py` đối soát 4 cấu hình qua API `GET`.

### 9.3. TV3 (chủ trì `Finance`, `Notification`, `LOG01`, `RUN01`, `DUP01`, `CMP01`, `GUIDE01`, `REP03`, `FINAL01`)
- **Trọng tâm chuyên sâu:** Quy tắc tính học phí của `Finance`, cơ chế mock `SIMULATED` của `Notification`, ghi nhật ký tập trung `hub/logger.py`, script chạy cụm (`scripts/run_cluster.py start|status|stop`, `scripts/reset_demo.py`), kiểm thử lũy đẳng `DUP01`, đối soát 4 cấu hình `CMP01`, hướng dẫn chạy `GUIDE01` và tổng hợp báo cáo `FINAL01` theo phân công.
- **Phần ngoài module TV3 cần tự điền xác nhận trước mốc `M06`:**
  - Giải thích luồng `Academic` lưu `PENDING` + `p2p_client.py` vs `hub_client.py` (phần TV1).
  - Giải thích cơ chế `hub/router.py` + `hub/transformers.py`, mở rộng `EXTH` và 2 ca lỗi `TC-05`/`TC-07` (phần TV2).
  - *(Chờ TV3 rà soát và bổ sung ghi chú luyện tập cá nhân trước khi chốt `M06`.)*

---

## Bảng theo dõi sẵn sàng bảo vệ (`M06`)

| Thành viên | Tự chạy hai kiến trúc | Giải thích phần của hai bạn | Ca lỗi tự chạy | Người xác nhận |
|---|---|---|---|---|
| TV1 | Chưa kiểm tra | Chưa kiểm tra | Chưa kiểm tra | — |
| TV2 | Chưa kiểm tra | Chưa kiểm tra | Chưa kiểm tra | — |
| TV3 | Chưa kiểm tra | Chưa kiểm tra | Chưa kiểm tra | — |
