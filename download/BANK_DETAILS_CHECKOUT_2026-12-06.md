# PlayBeat Digital — Checkout Manual 银行收款信息上线（bank.txt 落地）
**Date:** 2026-12-06 · **Scope:** playbeat.digital only（playbeat.live 未做任何改动）
**Deploy:** `playbeat-digital` worker `5d53afdd-99c4-4384-b2cc-85002d94d0ae`（先 `70677329`，rev2 修复后重发）

## Owner 请求
上传 `bank.txt`（Playbeat Digital (Private) Limited 对公账户）→ 把收款账户信息接入
checkout，让 Manual 付款通道有真实、可复制的收款方信息。

## 落地内容

### 1. Checkout · Manual tab 新增收款账户面板（storefront bundle 手术补丁）
原来 Manual tab 只有一句 "Send $X USD or ₨Y PKR via your preferred rail"，
**没有任何收款账户信息**。现在替换为完整 Beneficiary Details 面板：

**Local Transfer (PKR) · NayaPay**
- Account Title: PLAYBEAT DIGITAL (PRIVATE) LIMITED
- Bank: NayaPay
- IBAN: PK67 NAYA 7887 2745 0402 5902（复制为无空格 `PK67NAYA7887274504025902`）
- Account Number: 7887 2745 0402 5902（复制 `7887274504025902`）
- NayaPay ID: playbeatdigital@nayapay

**International Wire (USD) · JPMorgan Chase**
- Account Holder: PLAYBEAT DIGITAL (PRIVATE) LIMITED
- Account Number: 30000001028806
- ACH Routing: 028000024
- Wire Routing: 021000021
- SWIFT/BIC: CHASUS33
- Bank: JP MORGAN CHASE BANK, N.A. · 383 MADISON AVENUE, NEW YORK, NY10179

12 行字段，每行一个 **Copy 按钮**（点击 → 剪贴板，按钮翻转为 "Copied" 1.6s）。
面板保留动态购物车金额（$X USD / ₨Y PKR），并提示：Easypaisa/JazzCash/Card/Raast
走 Rapid Gateway tab（即时到账），银行转账后把 TID 粘贴到 reference 提交核销。

### 2. Worker 侧单一事实源
`/api/config` 新增 `manualBank: { local, international }`（BANK_RAILS 常量），
字段含 compact 变体（IBAN/账号无空格版），admin 与 storefront 均可编程读取。

### 3. 修复记录（重要）
rev1 bundle 补丁把 12 行 JSX 拼接时漏了逗号 → 运行时 `(0,D.jsxs)(...)(0,D.jsxs)(...)`
链式调用 TypeError → 打开 Manual tab 时 React 整树卸载、checkout 消失。本地 headless
复现后定位（`]})(0,D.jsxs)(` 0 逗号），恢复备份重新打补丁（rows 逗号 join）后重发
（`5d53afdd`）。教训记入：bundle 手术补丁必须跑 runtime headless 验证，语法检查
（node --check）不覆盖此错误类别。

## 线上验证（headless，全部通过）
- `/api/config` → `manualBank` 两账户字段齐全（Chase / NayaPay）。
- Buy Now → Cart → Checkout → Manual Pay tab：14 项文案全部渲染、12 个 Copy 按钮、
  行高统一 16px、面板 490px 居中（`download/panel-screenshots/shot-checkout-bank-details.png`）。
- Copy 按钮 → 剪贴板读到 compact IBAN `PK67NAYA7887274504025902`，按钮翻转 "Copied"。
- 移动端 390px：面板**零新增**横向溢出（存量 15px 溢出来自页面旧元素，与本次无关，
  前后差值 0）。截图 `shot-checkout-bank-details-mobile.png`。
- 回归：PayPal `POST /api/paypal/create-order` → 410 ✓；未登录 `POST /api/orders/manual`
  → 401 SIGNIN_REQUIRED ✓；`defaultRail: rapid` + `rapid.environment: LIVE` 未变 ✓。

## 文件 / 备份
- `pbwork/worker.final.js`（backup `worker.final.js.bak-bank-20261206`）
- `pbwork/dist/assets/index-CB80RdSZ.js`（backup `pbwork/index-CB80RdSZ.js.bak-bank-20261206`，
  存 pbwork/ 根、不随 dist 部署；dist 内曾有的 `index.html.bak-pub-20261206` 已移出）
- 补丁/验证脚本：`scripts/bank_details_1206.py`、`bundle_bank_1206.py`、
  `verify_bank_details_1206.js`、`layout_check_1206.js`
- `upload/bank.txt` 未入备份仓库（upload/ 按惯例排除；账户信息已随部署文件公开）

## 收入事实（不变）
verified revenue 仍为 **$0.00**——只有 USDT TRC-20 ≥15 确认或 Rapid LIVE 实付才计数。
