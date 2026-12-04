# Chuẩn bị bảo vệ — Chủ đề 05 (QA01)

**Chủ trì:** TV2 (`QA01`); cả nhóm luyện tập và ghi kết quả thực tế ở mốc `M06`. Hiện tại chưa có xác nhận mọi thành viên đã giải thích được toàn hệ thống.

---

## 1. Giải thích một đăng ký đi qua P2P và Hub; mapping nằm ở đâu?

* **Luồng chung tại `Academic` (cổng `8001`):** Client gửi `POST /registrations` (`student_id`, `course_code`, `semester`). `Academic` kiểm tra danh mục riêng (`students`, `courses`, `semesters`), sinh `registration_id` và `event_id` (UUID), lưu bản ghi trạng thái `PENDING` vào `academic.db` bằng transaction `BEGIN IMMEDIATE` rồi mới điều phối tích hợp.
* **Nhánh P2P (`ARCH=P2P`):** `Academic` gọi `services/academic/p2p_client.py` để gửi HTTP trực tiếp và tuần tự tới từng dịch vụ đích (`LMS:8002`, `Finance:8003`, và sau mở rộng là `Notification:8004`).
  * **Mapping nằm ở ứng dụng nguồn (`Academic`):** chính `p2p_client.py` phải biết URL và tự biến đổi dữ liệu sang schema riêng của từng đích (`learner_code`/`class_id` cho LMS, `payer_id`/`course_ref` cho Finance).
* **Nhánh Hub-and-Spoke (`ARCH=HUB`):** `Academic` gọi `services/academic/hub_client.py` gửi **một sự kiện chuẩn (`COURSE_REGISTERED`)** duy nhất tới `Integration Hub` (cổng `8000`, endpoint `POST /events/register`). `Hub` đọc `hub/routes.json`, gọi tuần tự từng đích, ghi log điều phối tập trung (`hub/logger.py`) và trả kết quả tổng hợp về `Academic`.
  * **Mapping nằm tập trung ở `Integration Hub`:** cụ thể trong `hub/transformers.py` (`map_lms_payload`, `map_finance_payload`, và sau mở rộng là mapper Notification đã triển khai). `Academic` hoàn toàn không biết URL hay schema của các dịch vụ đích.

---

## 2. Vì sao demo một nguồn có P2P 2/3 quan hệ, Hub 3/4? Phân biệt với mô hình đủ cặp.

* **Trong bài toán demo hiện tại (1 nguồn phát — `Academic` gửi một chiều tới $N-1$ đích):**
  * **Baseline 3 ứng dụng (`Academic`, `LMS`, `Finance`):** P2P có **2** quan hệ (`Academic → LMS`, `Academic → Finance`); Hub có **3** quan hệ (`Academic → Hub`, `Hub → LMS`, `Hub → Finance`).
  * **Mở rộng 4 ứng dụng (thêm `Notification`):** P2P có **3** quan hệ; Hub có **4** quan hệ.
  * *Kết luận trung thực:* Ở mô hình 1 nguồn phát quy mô nhỏ, Hub **không** giảm số quan hệ tích hợp có hướng (thậm chí nhiều hơn 1 đoạn nối vào Hub). Giá trị của Hub trong demo nằm ở **tách rời phụ thuộc (decoupling)** — `Academic` không cần sửa code khi thêm đích — và **tập trung hóa** định tuyến, ánh xạ, ghi log.
* **Trong mô hình đủ cặp (Full Mesh — mọi ứng dụng đều có thể giao tiếp với nhau):**
  * **P2P:** Số kết nối tăng theo bậc hai $\frac{N(N-1)}{2}$ cặp vô hướng (hoặc $N(N-1)$ kênh có hướng). Ví dụ: 4 ứng dụng = 6 cặp; 10 ứng dụng = 45 cặp.
  * **Hub-and-Spoke:** Số kết nối tăng tuyến tính theo $N$ (mỗi ứng dụng chỉ nối đúng 1 kênh vào Hub). Khi $N$ lớn, Hub giảm mạnh độ phức tạp kết nối và chi phí bảo trì.

---

## 3. Finance lỗi thì dữ liệu nào đã lưu, `PARTIAL` nghĩa là gì?

* **Dữ liệu khi Finance dừng:** TC-06 là P2P bốn app đã có bằng chứng; TC-07 là Hub bốn app còn chờ FAILH (EXTH/TC-04 đã đạt). Khi Notification bật, kỳ vọng có ba kết quả đích:
  1. **`Academic` (`academic.db`):** Đã lưu bản ghi đăng ký ngay từ bước `PENDING`, sau đó cập nhật `integration_status = "PARTIAL"` cùng mảng `deliveries` (LMS SUCCESS, Finance FAILED/CONNECTION_ERROR và Notification SUCCESS khi bật).
  2. **`LMS` (`lms.db`):** Đã lưu thành công bản ghi ghi danh (`status = "ENROLLED"`, `201`), vì lỗi ở `Finance` không chặn và không rollback các đích khác.
  3. **`Finance` (`finance.db`):** Không có hóa đơn nào được tạo.
  4. **Notification:** Đã lưu thông báo SIMULATED nếu dịch vụ được bật và đang hoạt động.
  5. **Integration Hub (kỳ vọng TC-07):** Ghi ba delivery: LMS SUCCESS, Finance FAILED, Notification SUCCESS. Với baseline ba app chỉ có hai đích, không gọi ca này là TC-07.
* **Ý nghĩa của `PARTIAL`:**
  * Trạng thái tổng hợp báo rằng **có ít nhất 1 dịch vụ đích xử lý thành công và ít nhất 1 dịch vụ đích thất bại** trong cùng một giao dịch đăng ký.
  * Hệ thống trả mã HTTP **`200`** (khác với `201` khi `SUCCESS` toàn bộ và `502`/`503` khi `FAILED` toàn bộ) để client biết đăng ký đã ghi nhận nhưng tích hợp chưa hoàn tất, cần đối soát hoặc bù dữ liệu cho đích lỗi.

---

## 4. Hub dừng ảnh hưởng luồng nào; `/health` các ứng dụng đích ra sao?

* **Ảnh hưởng khi `Integration Hub` dừng (`TC-05`):**
  * Toàn bộ luồng tích hợp của nhánh **Hub-and-Spoke (`ARCH=HUB`)** bị gián đoạn — đây là nhược điểm **Single Point of Failure (SPOF — Điểm lỗi đơn)** của kiến trúc Hub.
  * Khi client gửi `POST /registrations` tới `Academic`: bản ghi vẫn được lưu ở `academic.db` (không mất đơn đăng ký gốc), `hub_client` trả delivery `CONNECTION_ERROR`; `app.py` gọi repository cập nhật trạng thái thành `FAILED`, trả về client mã HTTP **`503`** với `deliveries` ghi lỗi ở `target: "hub"`.
  * **Không ảnh hưởng** đến các bản ghi đã lưu trước đó trong `Academic`, `LMS`, `Finance` và **không ảnh hưởng** đến nhánh P2P (`ARCH=P2P`).
* **Trạng thái `/health` của các ứng dụng đích:**
  * `GET /health` của `Academic` (`8001`), `LMS` (`8002`), `Finance` (`8003`), `Notification` (`8004`) **vẫn trả `200 OK` bình thường** vì mỗi dịch vụ chạy tiến trình và SQLite độc lập. Riêng `Hub` (`8000`) không phản hồi kết nối.

---

## 5. Thêm `Notification` sửa tệp/config nào? Đưa bằng chứng baseline/diff.

* **Ở P2P (`EXTP` — phải sửa trực tiếp ứng dụng nguồn `Academic`):**
  * Phải bổ sung adapter trực tiếp trong `services/academic/p2p_client.py` và bật cấu hình URL/flag `ENABLE_NOTIFICATION` của Academic; phạm vi tệp thay đổi đối chiếu theo patch EXTP để thêm hàm ánh xạ payload Notification và lời gọi HTTP tới cổng `8004`.
* **Ở Hub-and-Spoke (`EXTH`, đã ghép và kiểm chứng ngày 03/12):**
  * **Không sửa bất kỳ tệp nào trong `services/academic/`**, vì sự kiện canonical `COURSE_REGISTERED` đã mang sẵn trường `notification_recipient` ngay từ baseline.
  * Chỉ sửa phía Hub: thêm hàm ánh xạ trong `hub/transformers.py`, thêm route `notification` trong `hub/routes.json` và quy tắc kiểm tra ACK cho `notification` trong `hub/router.py`.
* **Bằng chứng đã có và phần còn chờ:**
  * Hai baseline đã có hồ sơ kỹ thuật tại `evidence/baseline_3app/p2p/` và `evidence/baseline_3app/hub/`; lượt kiểm tra bản ghép mới tại `evidence/merge_review_20261202/`.
  * Bảng diff số tệp/dòng thay đổi: [P2P_VS_HUB_CHANGE_DIFF.md](P2P_VS_HUB_CHANGE_DIFF.md) (đã có đối chiếu thực tế).
  * P2P mở rộng đã có `evidence/TC-03/` và `evidence/tv1_final_review/20261201/extension/`; Hub đã có `evidence/TC-04/` và lượt HTTP Hub4 riêng; không suy ra từ số test baseline.

---

## 6. Chống nhận lặp ở đâu; vì sao không tự khẳng định `exactly-once`?

* **Chống nhận lặp thực hiện ở 2 tầng độc lập:**
  1. **Tầng `Academic` (`TC-09` — chống trùng nghiệp vụ):** Khóa `UNIQUE(student_id, course_code, semester)` trong transaction `BEGIN IMMEDIATE`. Gửi lại cùng bộ 3 này trả **`409 REGISTRATION_EXISTS`** kèm `registration_id` và `event_id` cũ, **không** gửi lại sang Hub/đích.
  2. **Tầng dịch vụ đích (`TC-08` — Idempotency tại `LMS`, `Finance`, `Notification`):** Các đích dùng `UNIQUE(event_id)` và transaction `BEGIN IMMEDIATE`; LMS/Finance có thêm `UNIQUE(registration_id)`, Notification kiểm tra registration_id trong cùng transaction trước insert. Gửi lặp cùng `event_id` + cùng payload trả **`200`** (trả bản ghi cũ, không tạo dòng mới); trùng `event_id` khác payload hoặc trùng `registration_id` khác `event_id` trả **`409 EVENT_CONFLICT`**.
* **Vì sao không tự khẳng định `exactly-once`?**
  * Trong hệ thống phân tán giao tiếp qua HTTP đồng bộ không có giao dịch phân tán (2PC) hay hàng đợi bền vững (Outbox + Broker):
    * Nếu lỗi mạng/timeout xảy ra **sau khi đích đã ghi DB nhưng trước khi phản hồi về tới nguồn**, nguồn ghi nhận `TIMEOUT`/`FAILED` dù đích đã xử lý xong.
    * Nhóm quy định **không tự retry POST** nên phía gửi không đảm bảo mọi sự kiện chắc chắn tới đích (có thể rơi vào *at-most-once* khi đứt mạng).
  * Do đó, hệ thống chỉ khẳng định đúng thực tế: **có cơ chế chống trùng nghiệp vụ ở nguồn và xử lý lũy đẳng (idempotent) tại đích**, không tuyên bố *exactly-once delivery* trên toàn hệ thống.

---

## 7. Việc nào được làm song song khi contract đã đủ; đâu là phần phải đợi nghiệm thu thật?

* **Việc làm song song được ngay sau khi chốt `API_CONTRACT.md` (`M01`):**
  * Cài đặt độc lập từng dịch vụ (`Academic`, `LMS`, `Finance`, `Notification`, `Hub`) theo đúng schema và mã lỗi đã chốt.
  * Viết và chạy **unit test / contract test** dùng mock transport hoặc DB SQLite tạm (`test_common.py`, `test_academic.py`, `test_hub_client.py`, `test_transformers.py`, `test_lms.py`, `test_handoff_contract.py`).
  * Review chéo code từng module, chuẩn bị collection Postman smoke, vẽ sơ đồ kiến trúc, soạn tài liệu báo cáo khung và bộ câu hỏi bảo vệ (`QA01`).
* **Phần bắt buộc phải đợi đủ dịch vụ thật mới nghiệm thu (không dùng mock thay thế):**
  * Chạy **E2E baseline 3 ứng dụng thật** (`E2EP` / `E2EH`) và lưu bằng chứng `TC-01`, `TC-02`, `TC-09`, `evidence/baseline_3app/`.
  * Thực hiện nhánh **mở rộng 4 ứng dụng** (`EXTP` / `EXTH`), đo bảng diff thực tế và lưu `TC-03`, `TC-04` (chỉ làm sau khi chốt baseline).
  * Chạy **ca lỗi thật** tắt tiến trình `Hub` (`TC-05`) và tắt `Finance` (`TC-06`, `TC-07`).
  * Chốt môi trường (`ENV01`), **chạy chéo cài sạch** trên máy từng thành viên (`TC-10`) và luyện bảo vệ (`M06`).

---

## Bảng theo dõi sẵn sàng bảo vệ (`M06`)

| Thành viên | Tự chạy hai kiến trúc | Giải thích phần của hai bạn | Ca lỗi tự chạy | Người xác nhận |
|---|---|---|---|---|
| TV1 | Chưa kiểm tra | Chưa kiểm tra | Chưa kiểm tra | — |
| TV2 | Chưa kiểm tra | Chưa kiểm tra | Chưa kiểm tra | — |
| TV3 | Chưa kiểm tra | Chưa kiểm tra | Chưa kiểm tra | — |