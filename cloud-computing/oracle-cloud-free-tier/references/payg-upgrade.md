# PAYG Upgrade — Session Detail (2026-07-17)

## User Account

- **Cloud Account Name:** `truong93003` (found via `oci.identity.IdentityClient(config).get_tenancy(tenancy_id).data.name`)
- **User login:** `truong.9300@gmail.com`
- **Email (OCI):** `vananh.coin@gmail.com` (also the identity email)
- **Home region:** `ap-osaka-1` (KIX in OCI abbreviation)
- **Tenancy OCID:** `ocid1.tenancy.oc1..aaaaaaaatvdxinjfvfell25ul7s72hicmtem2cerqhirdg3hzwyztnwnkm4a`
- **IDCS domain:** `idcs-976d8c5563f9477cb1733c1bd426407d.identity.oraclecloud.com`
- **Data plane:** `auth.ap-hyderabad-1.oraclecloud.com` (Hyderabad)

## Login Process

### Direct Login URL (works)
```
https://cloud.oracle.com/?tenant=truong93003
```
This bypasses the oracle.com marketing page and goes straight to Oracle Cloud IDCS sign-in.

### IDCS Login Page
The IDCS login at `idcs-<uuid>.identity.oraclecloud.com/ui/v1/signin` uses Oracle JET framework with RequireJS dynamic module loading. The login form elements are `oj-input-text` (username) and `oj-input-password` (password), which are custom web components that render their input fields inside their shadow DOM.

### Browser Automation Notes

**❌ agent-browser tool** on Android Termux fails: `Error: Unsupported platform: android-arm64`

**✅ Selenium with Chromium** on Termux works but needs:
- `Service(executable_path="/data/data/com.termux/files/usr/bin/chromedriver")` — bypass Selenium Manager (doesn't support android/aarch64)
- Chrome flags: `--headless=new`, `--no-sandbox`, `--disable-dev-shm-usage`, `--single-process`, `--no-zygote`, `--enable-unsafe-swiftshader`
- Xvfb for display

### Finding Cloud Account Name
If unknown, query via OCI CLI/SDK:
```python
import oci
config = oci.config.from_file()
identity = oci.identity.IdentityClient(config)
tenancy = identity.get_tenancy(config['tenancy']).data
print(tenancy.name)  # e.g. "truong93003"
```

### Upgrade to PAYG (Console Only)
No API exists for the upgrade — it's console-only:
1. Login at `https://cloud.oracle.com/?tenant=<name>`
2. ☰ Menu → **Billing & Cost Management** → **Upgrade**
3. Select **Pay As You Go**
4. Enter payment information (Visa/MasterCard required)
5. Confirm — account stays on free tier limits, no charges unless exceeded

### Why Upgrade?
- **ARM capacity priority:** PAYG accounts get higher provisioning priority in crowded regions
- Still within always-free limits (2 OCPU / 12 GB ARM, 2 AMD micro, 200 GB storage)
- No charges incurred while staying within free tier limits
- Access to all subscribed regions (not just home)

## Troubleshooting: PAYG Upgrade Button Disabled

### Symptom
The "Upgrade your account" button on **Billing & Cost Management → Upgrade** is greyed out / unclickable.

### Common Causes

1. **Account type not selected** — Ensure **Individual** radio button is selected. Some accounts default to no selection.

2. **Terms checkbox not ticked** — Must tick "I agree to the terms and conditions" first.

3. **Invalid/expired payment method** — Card used at signup may be invalid. Click **Change Payment Method** to add a valid Visa/MasterCard.

4. **Account in restricted state** — Some free tier accounts (especially certain regions) have Active "Universal Credits Infrastructure" subscriptions at SGD 0.00 but the PAYG upgrade path is blocked server-side.

5. **Subscription already active** — If Subscriptions page shows Active Universal Credits (SGD 0.00), the account might already be on a paid plan → button disabled because there's nothing to upgrade to. Check Subscription Details (click the subscription ID link).

6. **Try direct URL:** `https://cloud.oracle.com/account-management/upgrade`

7. **Profile incomplete** — Missing address/phone/contact fields on Account Management page.

### No API/CLI Workaround
There is no API, CLI command, or SDK method for PAYG upgrade. Console-only. Do not attempt Selenium automation — Oracle JET shadow DOM + Akamai edge protection blocks automated browsers (403 on `/v2/cloudAccount`).

### If Still Stuck
The account may be region-restricted by Oracle's backend. Fallback options:
- Create a **new account** in an easy region (US East, Dubai) that supports PAYG upgrade
- Accept the **AMD micro shape** fallback
- Use a different cloud provider (Hetzner, Vultr) if ARM is essential
