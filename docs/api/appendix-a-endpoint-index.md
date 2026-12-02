# Phụ lục A — Index toàn bộ endpoint

> Sinh tự động từ `raw/fineract.json` (`1.17.0-SNAPSHOT`) bằng `tools/gen_index.py`.
> Sửa tay file này sẽ bị ghi đè ở lần chạy sau.

**971 operation** trên 605 path.

| Chương | Số operation |
| :-: | ---: |
| 01 — xác thực & danh tính | 29 |
| 02 — tổ chức & master data | 92 |
| 03 — khách hàng | 78 |
| 04 — nhóm & trung tâm | 40 |
| 05 — sản phẩm | 72 |
| 06 — tiết kiệm & tiền gửi | 104 |
| 07 — tín dụng | 161 |
| 08 — kế toán | 49 |
| 09 — vận hành | 163 |
| 10 — module mở rộng | 183 |

**Tầng:** `T1` = mục đầy đủ 6 khối · `T2` = 3 khối gọn · `T2-template` = schema form · `T3-mirror` = bản sao theo `externalId` · `T3-bulk` = Excel · `T3-internal` = máy móc nội bộ.

| # | Method | Path | Tag | Summary | Chương | Tầng | Lab |
| ---: | :--- | :--- | :--- | :--- | :-: | :--- | :--- |
| 1 | `POST` | `/v1/authentication` | Authentication HTTP Basic | Verify authentication | 01 | `T1` | ok |
| 2 | `POST` | `/v1/password/forgot` | Password Management | Request password reset | 01 | `T2` | ok |
| 3 | `GET` | `/v1/passwordpreferences` | Password preferences | List Password Preferences | 01 | `T2` | ok |
| 4 | `PUT` | `/v1/passwordpreferences` | Password preferences | Update password preferences | 01 | `T2` | ok |
| 5 | `GET` | `/v1/passwordpreferences/template` | Password preferences | List Application Password validation policies | 01 | `T2-template` | ok |
| 6 | `GET` | `/v1/permissions` | Permissions | List Application Permissions | 01 | `T2` | ok |
| 7 | `PUT` | `/v1/permissions` | Permissions | Enable/Disable Permissions for Maker Checker | 01 | `T2` | ok |
| 8 | `GET` | `/v1/roles` | Roles | List Roles | 01 | `T1` | ok |
| 9 | `POST` | `/v1/roles` | Roles | Create a New Role | 01 | `T2` | ok |
| 10 | `DELETE` | `/v1/roles/{roleId}` | Roles | Delete a Role | 01 | `T2` | ok |
| 11 | `GET` | `/v1/roles/{roleId}` | Roles | Retrieve a Role | 01 | `T2` | ok |
| 12 | `POST` | `/v1/roles/{roleId}` | Roles | Enable Role / Disable Role | 01 | `T2` | ok |
| 13 | `PUT` | `/v1/roles/{roleId}` | Roles | Update a Role | 01 | `T2` | ok |
| 14 | `GET` | `/v1/roles/{roleId}/permissions` | Roles | Retrieve a Role's Permissions | 01 | `T2` | ok |
| 15 | `PUT` | `/v1/roles/{roleId}/permissions` | Roles | Update a Role's Permissions | 01 | `T1` | ok |
| 16 | `GET` | `/v1/twofactor` | Two Factor | — | 01 | `T2` | ok |
| 17 | `POST` | `/v1/twofactor` | Two Factor | — | 01 | `T2` | ok |
| 18 | `POST` | `/v1/twofactor/invalidate` | Two Factor | — | 01 | `T2` | ok |
| 19 | `POST` | `/v1/twofactor/validate` | Two Factor | — | 01 | `T2` | ok |
| 20 | `GET` | `/v1/userdetails` | Fetch authenticated user details | Fetch authenticated user details
 | 01 | `T1` | ok |
| 21 | `GET` | `/v1/users` | Users | Retrieve list of users | 01 | `T1` | ok |
| 22 | `POST` | `/v1/users` | Users | Create a User | 01 | `T1` | ok |
| 23 | `GET` | `/v1/users/downloadtemplate` | Users | Download users template | 01 | `T3-bulk` | ok |
| 24 | `GET` | `/v1/users/template` | Users | Retrieve User Details Template | 01 | `T2-template` | ok |
| 25 | `POST` | `/v1/users/uploadtemplate` | Users | Upload users template | 01 | `T3-bulk` | ok |
| 26 | `DELETE` | `/v1/users/{userId}` | Users | Delete a User | 01 | `T2` | ok |
| 27 | `GET` | `/v1/users/{userId}` | Users | Retrieve a User | 01 | `T2` | ok |
| 28 | `PUT` | `/v1/users/{userId}` | Users | Update a User | 01 | `T2` | ok |
| 29 | `POST` | `/v1/users/{userId}/pwd` | Users | Change the password of a User | 01 | `T2` | ok |
| 30 | `GET` | `/v1/accountnumberformats` | Account number format | List Account number formats | 02 | `T2` | ok |
| 31 | `POST` | `/v1/accountnumberformats` | Account number format | Create an Account number format | 02 | `T2` | ok |
| 32 | `GET` | `/v1/accountnumberformats/template` | Account number format | Retrieve Account number format Template | 02 | `T2-template` | ok |
| 33 | `DELETE` | `/v1/accountnumberformats/{accountNumberFormatId}` | Account number format | Delete an Account number format | 02 | `T2` | ok |
| 34 | `GET` | `/v1/accountnumberformats/{accountNumberFormatId}` | Account number format | Retrieve an Account number format | 02 | `T2` | ok |
| 35 | `PUT` | `/v1/accountnumberformats/{accountNumberFormatId}` | Account number format | Update an Account number format | 02 | `T2` | ok |
| 36 | `GET` | `/v1/businessdate` | Business Date Management | List all business dates | 02 | `T1` | ok |
| 37 | `POST` | `/v1/businessdate` | Business Date Management | Update Business Date | 02 | `T1` | ok |
| 38 | `GET` | `/v1/businessdate/{type}` | Business Date Management | Retrieve a specific Business date | 02 | `T2` | ok |
| 39 | `GET` | `/v1/caches` | Cache | Retrieve Cache Types | 02 | `T2` | ok |
| 40 | `PUT` | `/v1/caches` | Cache | Switch Cache | 02 | `T2` | ok |
| 41 | `GET` | `/v1/codes` | Codes | Retrieve Codes | 02 | `T1` | ok |
| 42 | `POST` | `/v1/codes` | Codes | Create a Code | 02 | `T1` | ok |
| 43 | `GET` | `/v1/codes/name/{codeName}` | Codes | Retrieve a Code | 02 | `T2` | ok |
| 44 | `GET` | `/v1/codes/name/{codeName}/codevalues` | Code Values | List Code Values | 02 | `T2` | ok |
| 45 | `POST` | `/v1/codes/name/{codeName}/codevalues` | Code Values | Create a Code description | 02 | `T2` | ok |
| 46 | `DELETE` | `/v1/codes/name/{codeName}/codevalues/{codeValueId}` | Code Values | Delete a Code description | 02 | `T2` | ok |
| 47 | `GET` | `/v1/codes/name/{codeName}/codevalues/{codeValueId}` | Code Values | Retrieve a Code description | 02 | `T2` | ok |
| 48 | `PUT` | `/v1/codes/name/{codeName}/codevalues/{codeValueId}` | Code Values | Update a Code description | 02 | `T2` | ok |
| 49 | `DELETE` | `/v1/codes/{codeId}` | Codes | Delete a Code | 02 | `T2` | ok |
| 50 | `GET` | `/v1/codes/{codeId}` | Codes | Retrieve a Code | 02 | `T2` | ok |
| 51 | `PUT` | `/v1/codes/{codeId}` | Codes | Update a Code | 02 | `T2` | ok |
| 52 | `GET` | `/v1/codes/{codeId}/codevalues` | Code Values | List Code Values | 02 | `T2` | ok |
| 53 | `POST` | `/v1/codes/{codeId}/codevalues` | Code Values | Create a Code description | 02 | `T2` | ok |
| 54 | `DELETE` | `/v1/codes/{codeId}/codevalues/{codeValueId}` | Code Values | Delete a Code description | 02 | `T2` | ok |
| 55 | `GET` | `/v1/codes/{codeId}/codevalues/{codeValueId}` | Code Values | Retrieve a Code description | 02 | `T2` | ok |
| 56 | `PUT` | `/v1/codes/{codeId}/codevalues/{codeValueId}` | Code Values | Update a Code description | 02 | `T2` | ok |
| 57 | `GET` | `/v1/configurations` | Global Configuration | Retrieve Global Configuration / Retrieve Global Configuration for surveys | 02 | `T1` | ok |
| 58 | `PUT` | `/v1/configurations/name/{configName}` | Global Configuration | Update Global Configuration by name | 02 | `T1` | ok |
| 59 | `GET` | `/v1/configurations/name/{name}` | Global Configuration | Retrieve Global Configuration | 02 | `T2` | ok |
| 60 | `GET` | `/v1/configurations/{configId}` | Global Configuration | Retrieve Global Configuration | 02 | `T2` | ok |
| 61 | `PUT` | `/v1/configurations/{configId}` | Global Configuration | Update Global Configuration | 02 | `T2` | ok |
| 62 | `GET` | `/v1/currencies` | Currency | Retrieve Currency Configuration | 02 | `T1` | ok |
| 63 | `PUT` | `/v1/currencies` | Currency | Update Currency Configuration | 02 | `T1` | ok |
| 64 | `GET` | `/v1/entitytoentitymapping` | Fineract Entity | — | 02 | `T2` | ok |
| 65 | `DELETE` | `/v1/entitytoentitymapping/{mapId}` | Fineract Entity | — | 02 | `T2` | ok |
| 66 | `GET` | `/v1/entitytoentitymapping/{mapId}` | Fineract Entity | — | 02 | `T2` | ok |
| 67 | `PUT` | `/v1/entitytoentitymapping/{mapId}` | Fineract Entity | — | 02 | `T2` | ok |
| 68 | `GET` | `/v1/entitytoentitymapping/{mapId}/{fromId}/{toId}` | Fineract Entity | — | 02 | `T2` | ok |
| 69 | `POST` | `/v1/entitytoentitymapping/{relId}` | Fineract Entity | — | 02 | `T2` | ok |
| 70 | `GET` | `/v1/fieldconfiguration/{entity}` | Entity Field Configuration | Retrieves the Entity Field Configuration | 02 | `T2` | ok |
| 71 | `GET` | `/v1/funds` | Funds | Retrieve Funds | 02 | `T2` | ok |
| 72 | `POST` | `/v1/funds` | Funds | Create a Fund | 02 | `T2` | ok |
| 73 | `GET` | `/v1/funds/{fundId}` | Funds | Retrieve a Fund | 02 | `T2` | ok |
| 74 | `PUT` | `/v1/funds/{fundId}` | Funds | Update a Fund | 02 | `T2` | ok |
| 75 | `GET` | `/v1/holidays` | Holidays | List Holidays | 02 | `T1` | ok |
| 76 | `POST` | `/v1/holidays` | Holidays | Create a Holiday | 02 | `T1` | ok |
| 77 | `GET` | `/v1/holidays/template` | Holidays | Retrieve Holiday Template | 02 | `T2-template` | ok |
| 78 | `DELETE` | `/v1/holidays/{holidayId}` | Holidays | Delete a Holiday | 02 | `T2` | ok |
| 79 | `GET` | `/v1/holidays/{holidayId}` | Holidays | Retrieve a Holiday | 02 | `T2` | ok |
| 80 | `POST` | `/v1/holidays/{holidayId}` | Holidays | Activate a Holiday | 02 | `T2` | ok |
| 81 | `PUT` | `/v1/holidays/{holidayId}` | Holidays | Update a Holiday | 02 | `T2` | ok |
| 82 | `PUT` | `/v1/instance-mode` | Instance Mode | Changes the Fineract instance mode | 02 | `T2` | ok |
| 83 | `GET` | `/v1/jobs` | SCHEDULER JOB | Retrieve Scheduler Jobs | 02 | `T1` | ok |
| 84 | `GET` | `/v1/jobs/names` | Business Step Configuration | List Business Jobs | 02 | `T2` | ok |
| 85 | `GET` | `/v1/jobs/short-name/{shortName}` | SCHEDULER JOB | Retrieve a Job | 02 | `T2` | ok |
| 86 | `POST` | `/v1/jobs/short-name/{shortName}` | SCHEDULER JOB | Run a Job | 02 | `T2` | ok |
| 87 | `PUT` | `/v1/jobs/short-name/{shortName}` | SCHEDULER JOB | Update a Job | 02 | `T2` | ok |
| 88 | `GET` | `/v1/jobs/short-name/{shortName}/runhistory` | SCHEDULER JOB | Retrieve Job Run History | 02 | `T2` | ok |
| 89 | `GET` | `/v1/jobs/{jobId}` | SCHEDULER JOB | Retrieve a Job | 02 | `T2` | ok |
| 90 | `POST` | `/v1/jobs/{jobId}` | SCHEDULER JOB | Run a Job | 02 | `T2` | ok |
| 91 | `PUT` | `/v1/jobs/{jobId}` | SCHEDULER JOB | Update a Job | 02 | `T2` | ok |
| 92 | `GET` | `/v1/jobs/{jobId}/runhistory` | SCHEDULER JOB | Retrieve Job Run History | 02 | `T2` | ok |
| 93 | `GET` | `/v1/jobs/{jobName}/available-steps` | Business Step Configuration | List Business Step Configurations for a Job | 02 | `T2` | ok |
| 94 | `POST` | `/v1/jobs/{jobName}/inline` | Inline Job | Starts an inline Job | 02 | `T2` | ok |
| 95 | `GET` | `/v1/jobs/{jobName}/steps` | Business Step Configuration | List Business Step Configurations for a Job | 02 | `T2` | ok |
| 96 | `PUT` | `/v1/jobs/{jobName}/steps` | Business Step Configuration | List Business Step Configurations for a Job | 02 | `T2` | ok |
| 97 | `GET` | `/v1/offices` | Offices | List Offices | 02 | `T1` | ok |
| 98 | `POST` | `/v1/offices` | Offices | Create an Office | 02 | `T1` | ok |
| 99 | `GET` | `/v1/offices/downloadtemplate` | Offices | — | 02 | `T3-bulk` | ok |
| 100 | `GET` | `/v1/offices/external-id/{externalId}` | Offices | Retrieve an Office using external id | 02 | `T3-mirror` | ok |
| 101 | `PUT` | `/v1/offices/external-id/{externalId}` | Offices | Update Office | 02 | `T3-mirror` | ok |
| 102 | `GET` | `/v1/offices/template` | Offices | Retrieve Office Details Template | 02 | `T2-template` | ok |
| 103 | `POST` | `/v1/offices/uploadtemplate` | Offices | — | 02 | `T3-bulk` | ok |
| 104 | `GET` | `/v1/offices/{officeId}` | Offices | Retrieve an Office | 02 | `T1` | ok |
| 105 | `PUT` | `/v1/offices/{officeId}` | Offices | Update Office | 02 | `T2` | ok |
| 106 | `GET` | `/v1/paymenttypes` | Payment Type | Retrieve all Payment Types | 02 | `T1` | ok |
| 107 | `POST` | `/v1/paymenttypes` | Payment Type | Create a Payment Type | 02 | `T2` | ok |
| 108 | `DELETE` | `/v1/paymenttypes/{paymentTypeId}` | Payment Type | Delete a Payment Type | 02 | `T2` | ok |
| 109 | `GET` | `/v1/paymenttypes/{paymentTypeId}` | Payment Type | Retrieve a Payment Type | 02 | `T2` | ok |
| 110 | `PUT` | `/v1/paymenttypes/{paymentTypeId}` | Payment Type | Update a Payment Type | 02 | `T2` | ok |
| 111 | `GET` | `/v1/scheduler` | Scheduler | Retrieve Scheduler Status | 02 | `T2` | ok |
| 112 | `POST` | `/v1/scheduler` | Scheduler | Activate Scheduler Jobs / Suspend Scheduler Jobs | 02 | `T2` | ok |
| 113 | `GET` | `/v1/staff` | Staff | Retrieve Staff | 02 | `T2` | ok |
| 114 | `POST` | `/v1/staff` | Staff | Create a staff member | 02 | `T1` | ok |
| 115 | `GET` | `/v1/staff/downloadtemplate` | Staff | Download bulk import template | 02 | `T3-bulk` | ok |
| 116 | `POST` | `/v1/staff/uploadtemplate` | Staff | — | 02 | `T3-bulk` | ok |
| 117 | `GET` | `/v1/staff/{staffId}` | Staff | Retrieve a Staff Member | 02 | `T2` | ok |
| 118 | `PUT` | `/v1/staff/{staffId}` | Staff | Update a Staff Member | 02 | `T2` | ok |
| 119 | `GET` | `/v1/workingdays` | Working days | List Working days | 02 | `T2` | ok |
| 120 | `PUT` | `/v1/workingdays` | Working days | Update a Working Day | 02 | `T2` | ok |
| 121 | `GET` | `/v1/workingdays/template` | Working days | Working Days Template | 02 | `T2-template` | ok |
| 122 | `GET` | `/v1/client/addresses/template` | Clients Address | Retrieve client address template | 03 | `T2-template` | ok |
| 123 | `GET` | `/v1/client/{clientid}/addresses` | Clients Address | List all addresses for a Client | 03 | `T2` | ok |
| 124 | `POST` | `/v1/client/{clientid}/addresses` | Clients Address | Create an address for a Client | 03 | `T1` | ok |
| 125 | `PUT` | `/v1/client/{clientid}/addresses` | Clients Address | Update an address for a Client | 03 | `T2` | ok |
| 126 | `GET` | `/v1/clients` | Client | List Clients | 03 | `T1` | ok |
| 127 | `POST` | `/v1/clients` | Client | Create a Client | 03 | `T1` | ok |
| 128 | `GET` | `/v1/clients/downloadtemplate` | Client | Download client template for bulk import | 03 | `T3-bulk` | ok |
| 129 | `GET` | `/v1/clients/external-id/{clientExternalId}/transactions` | Client Transaction | List Client Transactions | 03 | `T3-mirror` | ok |
| 130 | `GET` | `/v1/clients/external-id/{clientExternalId}/transactions/external-id/{transactionExternalId}` | Client Transaction | Retrieve a Client Transaction | 03 | `T3-mirror` | ok |
| 131 | `POST` | `/v1/clients/external-id/{clientExternalId}/transactions/external-id/{transactionExternalId}` | Client Transaction | Undo a Client Transaction | 03 | `T3-mirror` | ok |
| 132 | `GET` | `/v1/clients/external-id/{clientExternalId}/transactions/{transactionId}` | Client Transaction | Retrieve a Client Transaction | 03 | `T3-mirror` | ok |
| 133 | `POST` | `/v1/clients/external-id/{clientExternalId}/transactions/{transactionId}` | Client Transaction | Undo a Client Transaction | 03 | `T3-mirror` | ok |
| 134 | `DELETE` | `/v1/clients/external-id/{externalId}` | Client | Delete a Client | 03 | `T3-mirror` | ok |
| 135 | `GET` | `/v1/clients/external-id/{externalId}` | Client | Retrieve a Client by External Id | 03 | `T3-mirror` | ok |
| 136 | `POST` | `/v1/clients/external-id/{externalId}` | Client | Activate a Client / Close a Client / Reject a Client / Withdraw a Client / Reactivate a Client / UndoReject a Client / UndoWithdraw a Client / Assign a Staff / Unassign a Staff / Update Default Savings Account / Propose a Client Transfer / Withdraw a Client Transfer / Reject a Client Transfer / Accept a Client Transfer / Propose and Accept a Client Transfer | 03 | `T3-mirror` | ok |
| 137 | `PUT` | `/v1/clients/external-id/{externalId}` | Client | Update a Client using the External Id | 03 | `T3-mirror` | ok |
| 138 | `GET` | `/v1/clients/external-id/{externalId}/accounts` | Client | Retrieve client accounts overview | 03 | `T3-mirror` | ok |
| 139 | `GET` | `/v1/clients/external-id/{externalId}/obligeedetails` | Client | Retrieve client obligee details | 03 | `T3-mirror` | ok |
| 140 | `GET` | `/v1/clients/external-id/{externalId}/transferproposaldate` | Client | Retrieve client transfer template | 03 | `T3-mirror` | ok |
| 141 | `GET` | `/v1/clients/template` | Client | Retrieve Client Details Template | 03 | `T2-template` | ok |
| 142 | `POST` | `/v1/clients/uploadtemplate` | Client | Upload client template for bulk import | 03 | `T3-bulk` | ok |
| 143 | `DELETE` | `/v1/clients/{clientId}` | Client | Delete a Client | 03 | `T1` | ok |
| 144 | `GET` | `/v1/clients/{clientId}` | Client | Retrieve a Client | 03 | `T1` | ok |
| 145 | `POST` | `/v1/clients/{clientId}` | Client | Activate a Client / Close a Client / Reject a Client / Withdraw a Client / Reactivate a Client / UndoReject a Client / UndoWithdraw a Client / Assign a Staff / Unassign a Staff / Update Default Savings Account / Propose a Client Transfer / Withdraw a Client Transfer / Reject a Client Transfer / Accept a Client Transfer / Propose and Accept a Client Transfer | 03 | `T1` | ok |
| 146 | `PUT` | `/v1/clients/{clientId}` | Client | Update a Client | 03 | `T1` | ok |
| 147 | `GET` | `/v1/clients/{clientId}/accounts` | Client | Retrieve client accounts overview | 03 | `T1` | ok |
| 148 | `GET` | `/v1/clients/{clientId}/charges` | Client Charges | List Client Charges | 03 | `T2` | ok |
| 149 | `POST` | `/v1/clients/{clientId}/charges` | Client Charges | Add Client Charge | 03 | `T2` | ok |
| 150 | `GET` | `/v1/clients/{clientId}/charges/template` | Client Charges | Retrieve client charge template | 03 | `T2-template` | ok |
| 151 | `DELETE` | `/v1/clients/{clientId}/charges/{chargeId}` | Client Charges | Delete a Client Charge | 03 | `T2` | ok |
| 152 | `GET` | `/v1/clients/{clientId}/charges/{chargeId}` | Client Charges | Retrieve a Client Charge | 03 | `T2` | ok |
| 153 | `POST` | `/v1/clients/{clientId}/charges/{chargeId}` | Client Charges | Pay a Client Charge / Waive a Client Charge | 03 | `T2` | ok |
| 154 | `GET` | `/v1/clients/{clientId}/collaterals` | Client Collateral Management | Get Clients Collateral Products | 03 | `T2` | ok |
| 155 | `POST` | `/v1/clients/{clientId}/collaterals` | Client Collateral Management | Add New Collateral For a Client | 03 | `T2` | ok |
| 156 | `GET` | `/v1/clients/{clientId}/collaterals/template` | Client Collateral Management | Get Client Collateral Template | 03 | `T2-template` | ok |
| 157 | `GET` | `/v1/clients/{clientId}/collaterals/{clientCollateralId}` | Client Collateral Management | Get Client Collateral Data | 03 | `T2` | ok |
| 158 | `DELETE` | `/v1/clients/{clientId}/collaterals/{collateralId}` | Client Collateral Management | Delete Client Collateral | 03 | `T2` | ok |
| 159 | `PUT` | `/v1/clients/{clientId}/collaterals/{collateralId}` | Client Collateral Management | Update New Collateral of a Client | 03 | `T2` | ok |
| 160 | `GET` | `/v1/clients/{clientId}/familymembers` | Client Family Member | List all client family members | 03 | `T2` | ok |
| 161 | `POST` | `/v1/clients/{clientId}/familymembers` | Client Family Member | Add a client family member | 03 | `T2` | ok |
| 162 | `GET` | `/v1/clients/{clientId}/familymembers/template` | Client Family Member | Retrieve client family member template | 03 | `T2-template` | ok |
| 163 | `DELETE` | `/v1/clients/{clientId}/familymembers/{familyMemberId}` | Client Family Member | Delete a client family member | 03 | `T2` | ok |
| 164 | `GET` | `/v1/clients/{clientId}/familymembers/{familyMemberId}` | Client Family Member | Retrieve a client family member | 03 | `T2` | ok |
| 165 | `PUT` | `/v1/clients/{clientId}/familymembers/{familyMemberId}` | Client Family Member | Update a client family member | 03 | `T2` | ok |
| 166 | `GET` | `/v1/clients/{clientId}/identifiers` | Client Identifier | List all Identifiers for a Client | 03 | `T2` | ok |
| 167 | `POST` | `/v1/clients/{clientId}/identifiers` | Client Identifier | Create an Identifier for a Client | 03 | `T1` | ok |
| 168 | `GET` | `/v1/clients/{clientId}/identifiers/template` | Client Identifier | Retrieve Client Identifier Details Template | 03 | `T2-template` | ok |
| 169 | `DELETE` | `/v1/clients/{clientId}/identifiers/{identifierId}` | Client Identifier | Delete a Client Identifier | 03 | `T2` | ok |
| 170 | `GET` | `/v1/clients/{clientId}/identifiers/{identifierId}` | Client Identifier | Retrieve a Client Identifier | 03 | `T2` | ok |
| 171 | `PUT` | `/v1/clients/{clientId}/identifiers/{identifierId}` | Client Identifier | Update a Client Identifier | 03 | `T2` | ok |
| 172 | `GET` | `/v1/clients/{clientId}/obligeedetails` | Client | Retrieve client obligee details | 03 | `T2` | ok |
| 173 | `GET` | `/v1/clients/{clientId}/transactions` | Client Transaction | List Client Transactions | 03 | `T2` | ok |
| 174 | `GET` | `/v1/clients/{clientId}/transactions/external-id/{transactionExternalId}` | Client Transaction | Retrieve a Client Transaction | 03 | `T3-mirror` | ok |
| 175 | `POST` | `/v1/clients/{clientId}/transactions/external-id/{transactionExternalId}` | Client Transaction | Undo a Client Transaction | 03 | `T3-mirror` | ok |
| 176 | `GET` | `/v1/clients/{clientId}/transactions/{transactionId}` | Client Transaction | Retrieve a Client Transaction | 03 | `T2` | ok |
| 177 | `POST` | `/v1/clients/{clientId}/transactions/{transactionId}` | Client Transaction | Undo a Client Transaction | 03 | `T2` | ok |
| 178 | `GET` | `/v1/clients/{clientId}/transferproposaldate` | Client | Retrieve client transfer template | 03 | `T2` | ok |
| 179 | `GET` | `/v1/collateral-management` | Collateral Management | Get All Collaterals | 03 | `T2` | ok |
| 180 | `POST` | `/v1/collateral-management` | Collateral Management | Create a new collateral | 03 | `T2` | ok |
| 181 | `GET` | `/v1/collateral-management/template` | Collateral Management | Get Collateral Template | 03 | `T2-template` | ok |
| 182 | `DELETE` | `/v1/collateral-management/{collateralId}` | Collateral Management | Delete a Collateral | 03 | `T2` | ok |
| 183 | `GET` | `/v1/collateral-management/{collateralId}` | Collateral Management | Get Collateral | 03 | `T2` | ok |
| 184 | `PUT` | `/v1/collateral-management/{collateralId}` | Collateral Management | Update Collateral | 03 | `T2` | ok |
| 185 | `GET` | `/v1/search` | Search API | Search Resources | 03 | `T1` | ok |
| 186 | `POST` | `/v1/search/advance` | Search API | Adhoc query search | 03 | `T2` | ok |
| 187 | `GET` | `/v1/search/template` | Search API | Retrive Adhoc Search query template | 03 | `T2-template` | ok |
| 188 | `GET` | `/v1/{entityType}/{entityId}/documents` | Documents | List documents | 03 | `T2` | ok |
| 189 | `POST` | `/v1/{entityType}/{entityId}/documents` | Documents | Create a Document | 03 | `T2` | ok |
| 190 | `DELETE` | `/v1/{entityType}/{entityId}/documents/{documentId}` | Documents | Remove a Document | 03 | `T2` | ok |
| 191 | `GET` | `/v1/{entityType}/{entityId}/documents/{documentId}` | Documents | Retrieve a Document | 03 | `T2` | ok |
| 192 | `PUT` | `/v1/{entityType}/{entityId}/documents/{documentId}` | Documents | Update a Document | 03 | `T2` | ok |
| 193 | `GET` | `/v1/{entityType}/{entityId}/documents/{documentId}/attachment` | Documents | Retrieve Binary File associated with Document | 03 | `T2` | ok |
| 194 | `GET` | `/v1/{resourceType}/{resourceId}/notes` | Notes | Retrieve a Resource's description | 03 | `T2` | ok |
| 195 | `POST` | `/v1/{resourceType}/{resourceId}/notes` | Notes | Add a Resource Note | 03 | `T2` | ok |
| 196 | `DELETE` | `/v1/{resourceType}/{resourceId}/notes/{noteId}` | Notes | Delete a Resource Note | 03 | `T2` | ok |
| 197 | `GET` | `/v1/{resourceType}/{resourceId}/notes/{noteId}` | Notes | Retrieve a Resource Note | 03 | `T2` | ok |
| 198 | `PUT` | `/v1/{resourceType}/{resourceId}/notes/{noteId}` | Notes | Update a Resource Note | 03 | `T2` | ok |
| 199 | `POST` | `/v2/clients/search` | ClientSearchV2 | Search Clients by text | 03 | `T2` | ok |
| 200 | `GET` | `/v1/centers` | Centers | List Centers | 04 | `T1` | ok |
| 201 | `POST` | `/v1/centers` | Centers | Create a Center | 04 | `T1` | ok |
| 202 | `GET` | `/v1/centers/downloadtemplate` | Centers | Download Centers Bulk Template | 04 | `T3-bulk` | ok |
| 203 | `GET` | `/v1/centers/template` | Centers | Retrieve a Center Template | 04 | `T2-template` | ok |
| 204 | `POST` | `/v1/centers/uploadtemplate` | Centers | Upload Centers Bulk Template | 04 | `T3-bulk` | ok |
| 205 | `DELETE` | `/v1/centers/{centerId}` | Centers | Delete a Center | 04 | `T2` | ok |
| 206 | `GET` | `/v1/centers/{centerId}` | Centers | Retrieve a Center | 04 | `T2` | ok |
| 207 | `POST` | `/v1/centers/{centerId}` | Centers | Activate a Center / Generate Collection Sheet / Save Collection Sheet / Close a Center / Associate Groups / Disassociate Groups | 04 | `T2` | ok |
| 208 | `PUT` | `/v1/centers/{centerId}` | Centers | Update a Center | 04 | `T2` | ok |
| 209 | `GET` | `/v1/centers/{centerId}/accounts` | Centers | Retrieve Center accounts overview | 04 | `T2` | ok |
| 210 | `POST` | `/v1/collectionsheet` | Collection Sheet | Generate Individual Collection Sheet / Save Collection Sheet | 04 | `T1` | ok |
| 211 | `GET` | `/v1/grouplevels` | Groups Level | Retrieve All Group Levels | 04 | `T1` | ok |
| 212 | `GET` | `/v1/groups` | Groups | List Groups | 04 | `T1` | ok |
| 213 | `POST` | `/v1/groups` | Groups | Create a Group | 04 | `T1` | ok |
| 214 | `GET` | `/v1/groups/downloadtemplate` | Groups | Download Groups Bulk Template | 04 | `T3-bulk` | ok |
| 215 | `GET` | `/v1/groups/template` | Groups | Retrieve Group Template | 04 | `T2-template` | ok |
| 216 | `POST` | `/v1/groups/uploadtemplate` | Groups | Upload Groups Bulk Template | 04 | `T3-bulk` | ok |
| 217 | `DELETE` | `/v1/groups/{groupId}` | Groups | Delete a Group | 04 | `T2` | ok |
| 218 | `GET` | `/v1/groups/{groupId}` | Groups | Retrieve a Group | 04 | `T1` | ok |
| 219 | `POST` | `/v1/groups/{groupId}` | Groups | Activate a Group / Associate Clients / Disassociate Clients / Transfer Clients across groups / Generate Collection Sheet / Save Collection Sheet / Unassign a Staff / Assign a Staff / Close a Group / Unassign a Role / Update a Role | 04 | `T1` | ok |
| 220 | `PUT` | `/v1/groups/{groupId}` | Groups | Update a Group | 04 | `T2` | ok |
| 221 | `GET` | `/v1/groups/{groupId}/accounts` | Groups | Retrieve Group accounts overview | 04 | `T2` | ok |
| 222 | `POST` | `/v1/groups/{groupId}/command/unassign_staff` | Groups | Unassign a Staff | 04 | `T2` | ok |
| 223 | `GET` | `/v1/groups/{groupId}/glimaccounts` | Groups | Retrieve GLIM Accounts for Group | 04 | `T2` | ok |
| 224 | `GET` | `/v1/groups/{groupId}/gsimaccounts` | Groups | Retrieve GSIM Accounts for Group | 04 | `T2` | ok |
| 225 | `GET` | `/v1/{entityType}/{entityId}/calendars` | Calendar | Retrieve Calendars by Entity | 04 | `T2` | ok |
| 226 | `POST` | `/v1/{entityType}/{entityId}/calendars` | Calendar | Create a Calendar | 04 | `T2` | ok |
| 227 | `GET` | `/v1/{entityType}/{entityId}/calendars/template` | Calendar | Retrieve Calendar Template | 04 | `T2-template` | ok |
| 228 | `DELETE` | `/v1/{entityType}/{entityId}/calendars/{calendarId}` | Calendar | Delete a Calendar | 04 | `T2` | ok |
| 229 | `GET` | `/v1/{entityType}/{entityId}/calendars/{calendarId}` | Calendar | Retrieve a Calendar | 04 | `T2` | ok |
| 230 | `PUT` | `/v1/{entityType}/{entityId}/calendars/{calendarId}` | Calendar | Update a Calendar | 04 | `T2` | ok |
| 231 | `GET` | `/v1/{entityType}/{entityId}/meetings` | Meetings | List Meetings | 04 | `T2` | ok |
| 232 | `POST` | `/v1/{entityType}/{entityId}/meetings` | Meetings | Create a Meeting | 04 | `T1` | ok |
| 233 | `GET` | `/v1/{entityType}/{entityId}/meetings/template` | Meetings | Retrieve Meeting Template | 04 | `T2-template` | ok |
| 234 | `DELETE` | `/v1/{entityType}/{entityId}/meetings/{meetingId}` | Meetings | Delete a Meeting | 04 | `T2` | ok |
| 235 | `GET` | `/v1/{entityType}/{entityId}/meetings/{meetingId}` | Meetings | Retrieve a Meeting | 04 | `T2` | ok |
| 236 | `POST` | `/v1/{entityType}/{entityId}/meetings/{meetingId}` | Meetings | Update Meeting Attendance | 04 | `T2` | ok |
| 237 | `PUT` | `/v1/{entityType}/{entityId}/meetings/{meetingId}` | Meetings | Update a Meeting | 04 | `T2` | ok |
| 238 | `GET` | `/v2/centers` | CentersV2 | List Centers | 04 | `T2` | ok |
| 239 | `GET` | `/v2/groups` | GroupsV2 | List Groups | 04 | `T2` | ok |
| 240 | `GET` | `/v1/charges` | Charges | Retrieve Charges | 05 | `T1` | ok |
| 241 | `POST` | `/v1/charges` | Charges | Create/Define a Charge | 05 | `T1` | ok |
| 242 | `GET` | `/v1/charges/template` | Charges | Retrieve Charge Template | 05 | `T2-template` | ok |
| 243 | `DELETE` | `/v1/charges/{chargeId}` | Charges | Delete a Charge | 05 | `T2` | ok |
| 244 | `GET` | `/v1/charges/{chargeId}` | Charges | Retrieve a Charge | 05 | `T2` | ok |
| 245 | `PUT` | `/v1/charges/{chargeId}` | Charges | Update a Charge | 05 | `T2` | ok |
| 246 | `GET` | `/v1/fixeddepositproducts` | Fixed Deposit Product | List Fixed Deposit Products | 05 | `T1` | ok |
| 247 | `POST` | `/v1/fixeddepositproducts` | Fixed Deposit Product | Create a Fixed Deposit Product | 05 | `T2` | ok |
| 248 | `GET` | `/v1/fixeddepositproducts/template` | Fixed Deposit Product | Retrieve Fixed Deposit Product Template | 05 | `T2-template` | ok |
| 249 | `DELETE` | `/v1/fixeddepositproducts/{productId}` | Fixed Deposit Product | Delete a Fixed Deposit Product | 05 | `T2` | ok |
| 250 | `GET` | `/v1/fixeddepositproducts/{productId}` | Fixed Deposit Product | Retrieve a Fixed Deposit Product | 05 | `T2` | ok |
| 251 | `PUT` | `/v1/fixeddepositproducts/{productId}` | Fixed Deposit Product | Update a Fixed Deposit Product | 05 | `T2` | ok |
| 252 | `GET` | `/v1/floatingrates` | Floating Rates | List Floating Rates | 05 | `T1` | ok |
| 253 | `POST` | `/v1/floatingrates` | Floating Rates | Create a new Floating Rate | 05 | `T2` | ok |
| 254 | `GET` | `/v1/floatingrates/{floatingRateId}` | Floating Rates | Retrieve Floating Rate | 05 | `T2` | ok |
| 255 | `PUT` | `/v1/floatingrates/{floatingRateId}` | Floating Rates | Update Floating Rate | 05 | `T2` | ok |
| 256 | `GET` | `/v1/interestratecharts` | Interest Rate Chart | Retrieve all Charts | 05 | `T2` | ok |
| 257 | `POST` | `/v1/interestratecharts` | Interest Rate Chart | Create a Chart | 05 | `T1` | ok |
| 258 | `GET` | `/v1/interestratecharts/template` | Interest Rate Chart | Retrieve Chart Details Template | 05 | `T2-template` | ok |
| 259 | `DELETE` | `/v1/interestratecharts/{chartId}` | Interest Rate Chart | Delete a Chart | 05 | `T2` | ok |
| 260 | `GET` | `/v1/interestratecharts/{chartId}` | Interest Rate Chart | Retrieve a Chart | 05 | `T2` | ok |
| 261 | `PUT` | `/v1/interestratecharts/{chartId}` | Interest Rate Chart | Update a Chart | 05 | `T2` | ok |
| 262 | `GET` | `/v1/interestratecharts/{chartId}/chartslabs` | Interest Rate Slab (A.K.A interest bands) | Retrieve all Slabs | 05 | `T2` | ok |
| 263 | `POST` | `/v1/interestratecharts/{chartId}/chartslabs` | Interest Rate Slab (A.K.A interest bands) | Create a Slab | 05 | `T2` | ok |
| 264 | `GET` | `/v1/interestratecharts/{chartId}/chartslabs/template` | Interest Rate Slab (A.K.A interest bands) | Retrieve Chart Slab Template | 05 | `T2-template` | ok |
| 265 | `DELETE` | `/v1/interestratecharts/{chartId}/chartslabs/{chartSlabId}` | Interest Rate Slab (A.K.A interest bands) | Delete a Slab | 05 | `T2` | ok |
| 266 | `GET` | `/v1/interestratecharts/{chartId}/chartslabs/{chartSlabId}` | Interest Rate Slab (A.K.A interest bands) | Retrieve a Slab | 05 | `T2` | ok |
| 267 | `PUT` | `/v1/interestratecharts/{chartId}/chartslabs/{chartSlabId}` | Interest Rate Slab (A.K.A interest bands) | Update a Slab | 05 | `T2` | ok |
| 268 | `GET` | `/v1/loanproducts` | Loan Products | List Loan Products | 05 | `T1` | ok |
| 269 | `POST` | `/v1/loanproducts` | Loan Products | Create a Loan Product | 05 | `T1` | ok |
| 270 | `GET` | `/v1/loanproducts/basic-details` | Loan Products Details | List Loan Products with basic details | 05 | `T2` | ok |
| 271 | `GET` | `/v1/loanproducts/external-id/{externalProductId}` | Loan Products | Retrieve a Loan Product | 05 | `T3-mirror` | ok |
| 272 | `PUT` | `/v1/loanproducts/external-id/{externalProductId}` | Loan Products | Update a Loan Product | 05 | `T3-mirror` | ok |
| 273 | `GET` | `/v1/loanproducts/template` | Loan Products | Retrieve Loan Product Details Template | 05 | `T2-template` | ok |
| 274 | `GET` | `/v1/loanproducts/{productId}` | Loan Products | Retrieve a Loan Product | 05 | `T2` | ok |
| 275 | `PUT` | `/v1/loanproducts/{productId}` | Loan Products | Update a Loan Product | 05 | `T2` | ok |
| 276 | `DELETE` | `/v1/loanproducts/{productId}/productmix` | Product Mix | Delete Product Mix | 05 | `T2` | ok |
| 277 | `GET` | `/v1/loanproducts/{productId}/productmix` | Product Mix | Retrieve Product Mix Template | 05 | `T2` | ok |
| 278 | `POST` | `/v1/loanproducts/{productId}/productmix` | Product Mix | Create Product Mix | 05 | `T1` | ok |
| 279 | `PUT` | `/v1/loanproducts/{productId}/productmix` | Product Mix | Update Product Mix | 05 | `T2` | ok |
| 280 | `GET` | `/v1/products/{type}` | Products | List Share Products | 05 | `T2` | ok |
| 281 | `POST` | `/v1/products/{type}` | Products | Create a Share Product | 05 | `T2` | ok |
| 282 | `GET` | `/v1/products/{type}/template` | Products | Retrieve Share Product Template | 05 | `T2-template` | ok |
| 283 | `GET` | `/v1/products/{type}/{productId}` | Products | Retrieve a Share Product | 05 | `T2` | ok |
| 284 | `POST` | `/v1/products/{type}/{productId}` | Products | Handle Share Product commands | 05 | `T2` | ok |
| 285 | `PUT` | `/v1/products/{type}/{productId}` | Products | Update a Share Product | 05 | `T2` | ok |
| 286 | `GET` | `/v1/rates` | Rate | List all rates | 05 | `T2` | ok |
| 287 | `POST` | `/v1/rates` | Rate | Create a rate | 05 | `T2` | ok |
| 288 | `GET` | `/v1/rates/{rateId}` | Rate | Retrieve a rate | 05 | `T2` | ok |
| 289 | `PUT` | `/v1/rates/{rateId}` | Rate | Update a rate | 05 | `T2` | ok |
| 290 | `GET` | `/v1/recurringdepositproducts` | Recurring Deposit Product | List Recuring Deposit Products | 05 | `T2` | ok |
| 291 | `POST` | `/v1/recurringdepositproducts` | Recurring Deposit Product | Create a Recurring Deposit Product | 05 | `T1` | ok |
| 292 | `GET` | `/v1/recurringdepositproducts/template` | Recurring Deposit Product | Retrieve Recurring Deposit Product Template | 05 | `T2-template` | ok |
| 293 | `DELETE` | `/v1/recurringdepositproducts/{productId}` | Recurring Deposit Product | Delete a Recurring Deposit Product | 05 | `T2` | ok |
| 294 | `GET` | `/v1/recurringdepositproducts/{productId}` | Recurring Deposit Product | Retrieve a Recurring Deposit Product | 05 | `T2` | ok |
| 295 | `PUT` | `/v1/recurringdepositproducts/{productId}` | Recurring Deposit Product | Update a Recurring Deposit Product | 05 | `T2` | ok |
| 296 | `GET` | `/v1/savingsproducts` | Savings Product | List Savings Products | 05 | `T1` | ok |
| 297 | `POST` | `/v1/savingsproducts` | Savings Product | Create a Savings Product | 05 | `T1` | ok |
| 298 | `GET` | `/v1/savingsproducts/template` | Savings Product | Retrieve Savings Product Template | 05 | `T2-template` | ok |
| 299 | `DELETE` | `/v1/savingsproducts/{productId}` | Savings Product | Delete a Savings Product | 05 | `T2` | ok |
| 300 | `GET` | `/v1/savingsproducts/{productId}` | Savings Product | Retrieve a Savings Product | 05 | `T2` | ok |
| 301 | `PUT` | `/v1/savingsproducts/{productId}` | Savings Product | Update a Savings Product | 05 | `T2` | ok |
| 302 | `GET` | `/v1/taxes/component` | Tax Components | List Tax Components | 05 | `T1` | ok |
| 303 | `POST` | `/v1/taxes/component` | Tax Components | Create a new Tax Component | 05 | `T2` | ok |
| 304 | `GET` | `/v1/taxes/component/template` | Tax Components | Retrieve Tax Component Template | 05 | `T2-template` | ok |
| 305 | `GET` | `/v1/taxes/component/{taxComponentId}` | Tax Components | Retrieve Tax Component | 05 | `T2` | ok |
| 306 | `PUT` | `/v1/taxes/component/{taxComponentId}` | Tax Components | Update Tax Component | 05 | `T2` | ok |
| 307 | `GET` | `/v1/taxes/group` | Tax Group | List Tax Group | 05 | `T2` | ok |
| 308 | `POST` | `/v1/taxes/group` | Tax Group | Create a new Tax Group | 05 | `T1` | ok |
| 309 | `GET` | `/v1/taxes/group/template` | Tax Group | Retrieve Tax Group Template | 05 | `T2-template` | ok |
| 310 | `GET` | `/v1/taxes/group/{taxGroupId}` | Tax Group | Retrieve Tax Group | 05 | `T2` | ok |
| 311 | `PUT` | `/v1/taxes/group/{taxGroupId}` | Tax Group | Update Tax Group | 05 | `T2` | ok |
| 312 | `GET` | `/v1/accounts/{type}` | Share Account | List share applications/accounts | 06 | `T2` | ok |
| 313 | `POST` | `/v1/accounts/{type}` | Share Account | Submit new share application | 06 | `T1` | ok |
| 314 | `GET` | `/v1/accounts/{type}/downloadtemplate` | Share Account | Download share accounts bulk imports template | 06 | `T3-bulk` | ok |
| 315 | `GET` | `/v1/accounts/{type}/template` | Share Account | Retrieve Share Account Template | 06 | `T2-template` | ok |
| 316 | `POST` | `/v1/accounts/{type}/uploadtemplate` | Share Account | Upload share accounts bulk imports data | 06 | `T3-bulk` | ok |
| 317 | `GET` | `/v1/accounts/{type}/{accountId}` | Share Account | Retrieve a share application/account | 06 | `T2` | ok |
| 318 | `POST` | `/v1/accounts/{type}/{accountId}` | Share Account | Approve share application / Undo approval share application / Reject share application / Activate a share account / Close a share account / Apply additional shares on a share account / Approve additional shares request on a share account / Reject additional shares request on a share account / Redeem shares on a share account | 06 | `T2` | ok |
| 319 | `PUT` | `/v1/accounts/{type}/{accountId}` | Share Account | Modify a share application | 06 | `T2` | ok |
| 320 | `GET` | `/v1/accounttransfers` | Account Transfers | List account transfers | 06 | `T2` | ok |
| 321 | `POST` | `/v1/accounttransfers` | Account Transfers | Create new Transfer | 06 | `T1` | ok |
| 322 | `POST` | `/v1/accounttransfers/refundByTransfer` | Account Transfers | Refund of an Active Loan by Transfer | 06 | `T2` | ok |
| 323 | `GET` | `/v1/accounttransfers/template` | Account Transfers | Retrieve Account Transfer Template | 06 | `T2-template` | ok |
| 324 | `GET` | `/v1/accounttransfers/templateRefundByTransfer` | Account Transfers | Retrieve Refund of an Active Loan by Transfer Template | 06 | `T2` | ok |
| 325 | `POST` | `/v1/accounttransfers/{accountTransferId}` | Account Transfers | Operation on active account transfer | 06 | `T2` | ok |
| 326 | `GET` | `/v1/accounttransfers/{transferId}` | Account Transfers | Retrieve account transfer | 06 | `T2` | ok |
| 327 | `GET` | `/v1/fixeddepositaccounts` | Fixed Deposit Account | List Fixed deposit applications/accounts | 06 | `T2` | ok |
| 328 | `POST` | `/v1/fixeddepositaccounts` | Fixed Deposit Account | Submit new fixed deposit application | 06 | `T1` | ok |
| 329 | `GET` | `/v1/fixeddepositaccounts/calculate-fd-interest` | Fixed Deposit Account | — | 06 | `T2` | ok |
| 330 | `GET` | `/v1/fixeddepositaccounts/downloadtemplate` | Fixed Deposit Account | — | 06 | `T3-bulk` | ok |
| 331 | `GET` | `/v1/fixeddepositaccounts/template` | Fixed Deposit Account | Retrieve Fixed Deposit Account Template | 06 | `T2-template` | ok |
| 332 | `GET` | `/v1/fixeddepositaccounts/transaction/downloadtemplate` | Fixed Deposit Account | — | 06 | `T3-bulk` | ok |
| 333 | `POST` | `/v1/fixeddepositaccounts/transaction/uploadtemplate` | Fixed Deposit Account | — | 06 | `T3-bulk` | ok |
| 334 | `POST` | `/v1/fixeddepositaccounts/uploadtemplate` | Fixed Deposit Account | — | 06 | `T3-bulk` | ok |
| 335 | `DELETE` | `/v1/fixeddepositaccounts/{accountId}` | Fixed Deposit Account | Delete a fixed deposit application | 06 | `T2` | ok |
| 336 | `GET` | `/v1/fixeddepositaccounts/{accountId}` | Fixed Deposit Account | Retrieve a fixed deposit application/account | 06 | `T2` | ok |
| 337 | `POST` | `/v1/fixeddepositaccounts/{accountId}` | Fixed Deposit Account | Approve fixed deposit application / Undo approval fixed deposit application / Reject fixed deposit application / Withdraw fixed deposit application / Activate a fixed deposit account / Close a fixed deposit account / Premature Close a fixed deposit account / Calculate Premature amount on Fixed deposit account / Calculate Interest on Fixed Deposit Account / Post Interest on Fixed Deposit Account | 06 | `T2` | ok |
| 338 | `PUT` | `/v1/fixeddepositaccounts/{accountId}` | Fixed Deposit Account | Modify a fixed deposit application | 06 | `T2` | ok |
| 339 | `GET` | `/v1/fixeddepositaccounts/{accountId}/template` | Fixed Deposit Account | — | 06 | `T2-template` | ok |
| 340 | `GET` | `/v1/fixeddepositaccounts/{fixedDepositAccountId}/transactions` | Fixed Deposit Account Transactions | List fixed deposit account transactions | 06 | `T2` | ok |
| 341 | `POST` | `/v1/fixeddepositaccounts/{fixedDepositAccountId}/transactions` | Fixed Deposit Account Transactions | — | 06 | `T2` | ok |
| 342 | `GET` | `/v1/fixeddepositaccounts/{fixedDepositAccountId}/transactions/template` | Fixed Deposit Account Transactions | Retrieve Fixed Deposit Account Transaction Template | 06 | `T2-template` | ok |
| 343 | `GET` | `/v1/fixeddepositaccounts/{fixedDepositAccountId}/transactions/{transactionId}` | Fixed Deposit Account Transactions | Retrieve a fixed deposit account transaction | 06 | `T2` | ok |
| 344 | `POST` | `/v1/fixeddepositaccounts/{fixedDepositAccountId}/transactions/{transactionId}` | Fixed Deposit Account Transactions | Adjust Transaction / Undo transaction | 06 | `T2` | ok |
| 345 | `GET` | `/v1/recurringdepositaccounts` | Recurring Deposit Account | List Recurring deposit applications/accounts | 06 | `T2` | ok |
| 346 | `POST` | `/v1/recurringdepositaccounts` | Recurring Deposit Account | Submit new recurring deposit application | 06 | `T1` | ok |
| 347 | `GET` | `/v1/recurringdepositaccounts/downloadtemplate` | Recurring Deposit Account | — | 06 | `T3-bulk` | ok |
| 348 | `GET` | `/v1/recurringdepositaccounts/template` | Recurring Deposit Account | Retrieve recurring Deposit Account Template | 06 | `T2-template` | ok |
| 349 | `GET` | `/v1/recurringdepositaccounts/transactions/downloadtemplate` | Recurring Deposit Account | — | 06 | `T3-bulk` | ok |
| 350 | `POST` | `/v1/recurringdepositaccounts/transactions/uploadtemplate` | Recurring Deposit Account | — | 06 | `T3-bulk` | ok |
| 351 | `POST` | `/v1/recurringdepositaccounts/uploadtemplate` | Recurring Deposit Account | — | 06 | `T3-bulk` | ok |
| 352 | `DELETE` | `/v1/recurringdepositaccounts/{accountId}` | Recurring Deposit Account | Delete a recurring deposit application | 06 | `T2` | ok |
| 353 | `GET` | `/v1/recurringdepositaccounts/{accountId}` | Recurring Deposit Account | Retrieve a recurring deposit application/account | 06 | `T2` | ok |
| 354 | `POST` | `/v1/recurringdepositaccounts/{accountId}` | Recurring Deposit Account | Approve recurring deposit application / Undo approval recurring deposit application / Reject recurring deposit application / Withdraw recurring deposit application / Activate a recurring deposit account / Update the recommended deposit amount for a recurring deposit account / Close a recurring deposit account / Premature Close a recurring deposit account / Calculate Premature amount on Recurring deposit account / Calculate Interest on recurring Deposit Account / Post Interest on recurring Deposit Account | 06 | `T2` | ok |
| 355 | `PUT` | `/v1/recurringdepositaccounts/{accountId}` | Recurring Deposit Account | Modify a recurring deposit application | 06 | `T2` | ok |
| 356 | `GET` | `/v1/recurringdepositaccounts/{accountId}/template` | Recurring Deposit Account | Retrieve recurring deposit account closure template | 06 | `T2-template` | ok |
| 357 | `POST` | `/v1/recurringdepositaccounts/{recurringDepositAccountId}/transactions` | Recurring Deposit Account Transactions | Deposit Transaction / Withdrawal Transaction | 06 | `T2` | ok |
| 358 | `GET` | `/v1/recurringdepositaccounts/{recurringDepositAccountId}/transactions/template` | Recurring Deposit Account Transactions | Retrieve Recurring Deposit Account Transaction Template | 06 | `T2-template` | ok |
| 359 | `GET` | `/v1/recurringdepositaccounts/{recurringDepositAccountId}/transactions/{transactionId}` | Recurring Deposit Account Transactions | Retrieve Recurring Deposit Account Transaction | 06 | `T2` | ok |
| 360 | `POST` | `/v1/recurringdepositaccounts/{recurringDepositAccountId}/transactions/{transactionId}` | Recurring Deposit Account Transactions | Adjust Transaction / Undo transaction | 06 | `T2` | ok |
| 361 | `GET` | `/v1/savingsaccounts` | Savings Account | List savings applications/accounts | 06 | `T1` | ok |
| 362 | `POST` | `/v1/savingsaccounts` | Savings Account | Submit new savings application | 06 | `T1` | ok |
| 363 | `GET` | `/v1/savingsaccounts/downloadtemplate` | Savings Account | — | 06 | `T3-bulk` | ok |
| 364 | `DELETE` | `/v1/savingsaccounts/external-id/{externalId}` | Savings Account | Delete a savings application by externalId | 06 | `T3-mirror` | ok |
| 365 | `GET` | `/v1/savingsaccounts/external-id/{externalId}` | Savings Account | Retrieve a savings account by external ID | 06 | `T3-mirror` | ok |
| 366 | `POST` | `/v1/savingsaccounts/external-id/{externalId}` | Savings Account | Approve savings application / Undo approval savings application / Assign Savings Officer / Unassign Savings Officer / Reject savings application / Withdraw savings application / Activate a savings account / Close a savings account / Calculate Interest on Savings Account / Post Interest on Savings Account / Block Savings Account / Unblock Savings Account / Block Savings Account Credit transactions / Unblock Savings Account Credit transactions / Block Savings Account Debit transactions / Unblock Savings Account debit transactions | 06 | `T3-mirror` | ok |
| 367 | `PUT` | `/v1/savingsaccounts/external-id/{externalId}` | Savings Account | Modify a savings application / Modify savings account withhold tax applicability by externalId | 06 | `T3-mirror` | ok |
| 368 | `POST` | `/v1/savingsaccounts/external-id/{savingsExternalId}/transactions` | Savings Account Transactions | Create a savings account transaction | 06 | `T3-mirror` | ok |
| 369 | `GET` | `/v1/savingsaccounts/external-id/{savingsExternalId}/transactions/external-id/{transactionExternalId}` | Savings Account Transactions | Retrieve a savings account transaction by external ID | 06 | `T3-mirror` | ok |
| 370 | `POST` | `/v1/savingsaccounts/external-id/{savingsExternalId}/transactions/external-id/{transactionExternalId}` | Savings Account Transactions | Undo/Reverse/Modify/Release Amount transaction API by external ID | 06 | `T3-mirror` | ok |
| 371 | `POST` | `/v1/savingsaccounts/external-id/{savingsExternalId}/transactions/query` | Savings Account Transactions | Advanced search Savings Account Transactions | 06 | `T3-mirror` | ok |
| 372 | `GET` | `/v1/savingsaccounts/external-id/{savingsExternalId}/transactions/search` | Savings Account Transactions | Search Savings Account Transactions | 06 | `T3-mirror` | ok |
| 373 | `GET` | `/v1/savingsaccounts/external-id/{savingsExternalId}/transactions/template` | Savings Account Transactions | Retrieve a savings account transaction template | 06 | `T3-mirror` | ok |
| 374 | `GET` | `/v1/savingsaccounts/external-id/{savingsExternalId}/transactions/{transactionId}` | Savings Account Transactions | Retrieve a savings account transaction | 06 | `T3-mirror` | ok |
| 375 | `POST` | `/v1/savingsaccounts/external-id/{savingsExternalId}/transactions/{transactionId}` | Savings Account Transactions | Undo/Reverse/Modify/Release Amount transaction API | 06 | `T3-mirror` | ok |
| 376 | `POST` | `/v1/savingsaccounts/gsim` | Savings Account | Submit a group savings (GSIM) application | 06 | `T2` | ok |
| 377 | `PUT` | `/v1/savingsaccounts/gsim/{parentAccountId}` | Savings Account | Update a group savings (GSIM) application | 06 | `T2` | ok |
| 378 | `POST` | `/v1/savingsaccounts/gsimcommands/{parentAccountId}` | Savings Account | Act on a group savings (GSIM) application | 06 | `T2` | ok |
| 379 | `GET` | `/v1/savingsaccounts/template` | Savings Account | Retrieve Savings Account Template | 06 | `T2-template` | ok |
| 380 | `GET` | `/v1/savingsaccounts/transactions/downloadtemplate` | Savings Account | — | 06 | `T3-bulk` | ok |
| 381 | `POST` | `/v1/savingsaccounts/transactions/uploadtemplate` | Savings Account | — | 06 | `T3-bulk` | ok |
| 382 | `POST` | `/v1/savingsaccounts/uploadtemplate` | Savings Account | — | 06 | `T3-bulk` | ok |
| 383 | `DELETE` | `/v1/savingsaccounts/{accountId}` | Savings Account | Delete a savings application | 06 | `T2` | ok |
| 384 | `GET` | `/v1/savingsaccounts/{accountId}` | Savings Account | Retrieve a savings account | 06 | `T1` | ok |
| 385 | `POST` | `/v1/savingsaccounts/{accountId}` | Savings Account | Approve savings application / Undo approval savings application / Assign Savings Officer / Unassign Savings Officer / Reject savings application / Withdraw savings application / Activate a savings account / Close a savings account / Calculate Interest on Savings Account / Post Interest on Savings Account / Block Savings Account / Unblock Savings Account / Block Savings Account Credit transactions / Unblock Savings Account Credit transactions / Block Savings Account Debit transactions / Unblock Savings Account debit transactions | 06 | `T1` | ok |
| 386 | `PUT` | `/v1/savingsaccounts/{accountId}` | Savings Account | Modify a savings application / Modify savings account withhold tax applicability | 06 | `T2` | ok |
| 387 | `GET` | `/v1/savingsaccounts/{savingsAccountId}/charges` | Savings Charges | List Savings Charges | 06 | `T2` | ok |
| 388 | `POST` | `/v1/savingsaccounts/{savingsAccountId}/charges` | Savings Charges | Create a Savings account Charge | 06 | `T2` | ok |
| 389 | `GET` | `/v1/savingsaccounts/{savingsAccountId}/charges/template` | Savings Charges | Retrieve Savings Charges Template | 06 | `T2-template` | ok |
| 390 | `DELETE` | `/v1/savingsaccounts/{savingsAccountId}/charges/{savingsAccountChargeId}` | Savings Charges | Delete a Savings account Charge | 06 | `T2` | ok |
| 391 | `GET` | `/v1/savingsaccounts/{savingsAccountId}/charges/{savingsAccountChargeId}` | Savings Charges | Retrieve a Savings account Charge | 06 | `T2` | ok |
| 392 | `POST` | `/v1/savingsaccounts/{savingsAccountId}/charges/{savingsAccountChargeId}` | Savings Charges | Pay a Savings account Charge / Waive off a Savings account Charge / Inactivate a Savings account Charge | 06 | `T2` | ok |
| 393 | `PUT` | `/v1/savingsaccounts/{savingsAccountId}/charges/{savingsAccountChargeId}` | Savings Charges | Update a Savings account Charge | 06 | `T2` | ok |
| 394 | `GET` | `/v1/savingsaccounts/{savingsId}/onholdtransactions` | Deposit Account On Hold Fund Transactions | Retrieve deposit account on hold fund transactions | 06 | `T2` | ok |
| 395 | `POST` | `/v1/savingsaccounts/{savingsId}/transactions` | Savings Account Transactions | Create a savings account transaction | 06 | `T1` | ok |
| 396 | `GET` | `/v1/savingsaccounts/{savingsId}/transactions/external-id/{transactionExternalId}` | Savings Account Transactions | Retrieve a savings account transaction by external ID | 06 | `T3-mirror` | ok |
| 397 | `POST` | `/v1/savingsaccounts/{savingsId}/transactions/external-id/{transactionExternalId}` | Savings Account Transactions | Undo/Reverse/Modify/Release Amount transaction API by external ID | 06 | `T3-mirror` | ok |
| 398 | `POST` | `/v1/savingsaccounts/{savingsId}/transactions/query` | Savings Account Transactions | Advanced search Savings Account Transactions | 06 | `T2` | ok |
| 399 | `GET` | `/v1/savingsaccounts/{savingsId}/transactions/search` | Savings Account Transactions | Search Savings Account Transactions | 06 | `T1` | ok |
| 400 | `GET` | `/v1/savingsaccounts/{savingsId}/transactions/template` | Savings Account Transactions | Retrieve a savings account transaction template | 06 | `T2-template` | ok |
| 401 | `GET` | `/v1/savingsaccounts/{savingsId}/transactions/{transactionId}` | Savings Account Transactions | Retrieve a savings account transaction | 06 | `T2` | ok |
| 402 | `POST` | `/v1/savingsaccounts/{savingsId}/transactions/{transactionId}` | Savings Account Transactions | Undo/Reverse/Modify/Release Amount transaction API | 06 | `T2` | ok |
| 403 | `GET` | `/v1/shareproduct/{productId}/dividend` | Self Dividend | List all share dividends | 06 | `T2` | ok |
| 404 | `POST` | `/v1/shareproduct/{productId}/dividend` | Self Dividend | Create a share dividend | 06 | `T2` | ok |
| 405 | `DELETE` | `/v1/shareproduct/{productId}/dividend/{dividendId}` | Self Dividend | Delete a share dividend | 06 | `T2` | ok |
| 406 | `GET` | `/v1/shareproduct/{productId}/dividend/{dividendId}` | Self Dividend | Retrieve a share dividend | 06 | `T2` | ok |
| 407 | `PUT` | `/v1/shareproduct/{productId}/dividend/{dividendId}` | Self Dividend | Update a share dividend | 06 | `T2` | ok |
| 408 | `GET` | `/v1/standinginstructionrunhistory` | Standing Instructions History | Standing Instructions Logged History | 06 | `T1` | ok |
| 409 | `GET` | `/v1/standinginstructions` | Standing Instructions | List Standing Instructions | 06 | `T2` | ok |
| 410 | `POST` | `/v1/standinginstructions` | Standing Instructions | Create new Standing Instruction | 06 | `T1` | ok |
| 411 | `GET` | `/v1/standinginstructions/template` | Standing Instructions | Retrieve Standing Instruction Template | 06 | `T2-template` | ok |
| 412 | `GET` | `/v1/standinginstructions/{standingInstructionId}` | Standing Instructions | Retrieve Standing Instruction | 06 | `T2` | ok |
| 413 | `PUT` | `/v1/standinginstructions/{standingInstructionId}` | Standing Instructions | Update Standing Instruction / Delete Standing Instruction | 06 | `T2` | ok |
| 414 | `GET` | `/v2/fixeddepositaccounts` | FixedDepositAccountsV2 | List Fixed deposit applications/accounts | 06 | `T2` | ok |
| 415 | `GET` | `/v2/recurringdepositaccounts` | RecurringDepositAccountsV2 | List Recurring deposit applications/accounts | 06 | `T2` | ok |
| 416 | `DELETE` | `/v1/internal/loan/progressive/{loanId}/model` | Progressive Loan | Delete ProgressiveLoanInterestScheduleModel By Loan ID | 07 | `T3-internal` | ok |
| 417 | `GET` | `/v1/internal/loan/progressive/{loanId}/model` | Progressive Loan | Fetch ProgressiveLoanInterestScheduleModel | 07 | `T3-internal` | ok |
| 418 | `POST` | `/v1/internal/loan/progressive/{loanId}/model` | Progressive Loan | Update and Save ProgressiveLoanInterestScheduleModel | 07 | `T3-internal` | ok |
| 419 | `POST` | `/v1/internal/loans/{loanId}/place-lock/{lockOwner}` | Loan Account Lock | — | 07 | `T3-internal` | ok |
| 420 | `GET` | `/v1/loan-collateral-management/{collateralId}` | Loan Collateral Management | Get Loan Collateral Details | 07 | `T2` | ok |
| 421 | `DELETE` | `/v1/loan-collateral-management/{id}` | Loan Collateral Management | Delete Loan Collateral | 07 | `T2` | ok |
| 422 | `GET` | `/v1/loan-originators` | Loan Originators | List all loan originators | 07 | `T2` | ok |
| 423 | `POST` | `/v1/loan-originators` | Loan Originators | Create a new loan originator | 07 | `T2` | ok |
| 424 | `DELETE` | `/v1/loan-originators/external-id/{externalId}` | Loan Originators | Delete a loan originator by external ID | 07 | `T3-mirror` | ok |
| 425 | `GET` | `/v1/loan-originators/external-id/{externalId}` | Loan Originators | Retrieve a loan originator by external ID | 07 | `T3-mirror` | ok |
| 426 | `PUT` | `/v1/loan-originators/external-id/{externalId}` | Loan Originators | Update a loan originator by external ID | 07 | `T3-mirror` | ok |
| 427 | `GET` | `/v1/loan-originators/template` | Loan Originators | Get loan originator template data | 07 | `T2-template` | ok |
| 428 | `DELETE` | `/v1/loan-originators/{originatorId}` | Loan Originators | Delete a loan originator by ID | 07 | `T2` | ok |
| 429 | `GET` | `/v1/loan-originators/{originatorId}` | Loan Originators | Retrieve a loan originator by ID | 07 | `T2` | ok |
| 430 | `PUT` | `/v1/loan-originators/{originatorId}` | Loan Originators | Update a loan originator by ID | 07 | `T2` | ok |
| 431 | `GET` | `/v1/loans` | Loans | List Loans | 07 | `T1` | ok |
| 432 | `POST` | `/v1/loans` | Loans | Calculate loan repayment schedule / Submit a new Loan Application | 07 | `T1` | ok |
| 433 | `GET` | `/v1/loans/at-date/external-id/{loanExternalId}` | LoansPointInTime | — | 07 | `T3-mirror` | ok |
| 434 | `POST` | `/v1/loans/at-date/search` | LoansPointInTime | — | 07 | `T2` | ok |
| 435 | `POST` | `/v1/loans/at-date/search/external-id` | LoansPointInTime | — | 07 | `T3-mirror` | ok |
| 436 | `GET` | `/v1/loans/at-date/{loanId}` | LoansPointInTime | — | 07 | `T1` | ok |
| 437 | `POST` | `/v1/loans/catch-up` | Loan COB Catch Up | Executes Loan COB Catch Up | 07 | `T1` | ok |
| 438 | `GET` | `/v1/loans/downloadtemplate` | Loans | — | 07 | `T3-bulk` | ok |
| 439 | `DELETE` | `/v1/loans/external-id/{loanExternalId}` | Loans | Delete a Loan Application | 07 | `T3-mirror` | ok |
| 440 | `GET` | `/v1/loans/external-id/{loanExternalId}` | Loans | Retrieve a Loan | 07 | `T3-mirror` | ok |
| 441 | `POST` | `/v1/loans/external-id/{loanExternalId}` | Loans | Approve Loan Application / Recover Loan Guarantee / Undo Loan Application Approval / Assign a Loan Officer / Unassign a Loan Officer / Reject Loan Application / Applicant Withdraws from Loan Application / Disburse Loan Disburse Loan To Savings Account / Undo Loan Disbursal | 07 | `T3-mirror` | ok |
| 442 | `PUT` | `/v1/loans/external-id/{loanExternalId}` | Loans | Modify a loan application | 07 | `T3-mirror` | ok |
| 443 | `GET` | `/v1/loans/external-id/{loanExternalId}/approved-amount` | Loans | Collects and returns the approved amount modification history for a given loan | 07 | `T3-mirror` | ok |
| 444 | `PUT` | `/v1/loans/external-id/{loanExternalId}/approved-amount` | Loans | Modifies the approved amount of the loan | 07 | `T3-mirror` | ok |
| 445 | `PUT` | `/v1/loans/external-id/{loanExternalId}/available-disbursement-amount` | Loans | Modifies the available disbursement amount of the loan | 07 | `T3-mirror` | ok |
| 446 | `GET` | `/v1/loans/external-id/{loanExternalId}/buydown-fees` | Loan Buy Down Fees | Get the amortization details of Buy Down fees for a loan by external ID | 07 | `T3-mirror` | ok |
| 447 | `GET` | `/v1/loans/external-id/{loanExternalId}/buydown-fees/external-id/{loanTransactionExternalId}` | Loan Buy Down Fees | Retrieve a BuyDown Fees allocation data | 07 | `T3-mirror` | ok |
| 448 | `GET` | `/v1/loans/external-id/{loanExternalId}/buydown-fees/{loanTransactionId}` | Loan Buy Down Fees | Retrieve a BuyDown Fees allocation data | 07 | `T3-mirror` | ok |
| 449 | `GET` | `/v1/loans/external-id/{loanExternalId}/capitalized-incomes` | Loan Capitalized Income | Get the amortization details of Capitalized Income for a loan by external ID | 07 | `T3-mirror` | ok |
| 450 | `GET` | `/v1/loans/external-id/{loanExternalId}/capitalized-incomes/external-id/{loanTransactionExternalId}` | Loan Capitalized Income | Retrieve a capitalized income allocation data | 07 | `T3-mirror` | ok |
| 451 | `GET` | `/v1/loans/external-id/{loanExternalId}/capitalized-incomes/{loanTransactionId}` | Loan Capitalized Income | Retrieve a capitalized income allocation data | 07 | `T3-mirror` | ok |
| 452 | `GET` | `/v1/loans/external-id/{loanExternalId}/charges` | Loan Charges | List Loan Charges | 07 | `T3-mirror` | ok |
| 453 | `POST` | `/v1/loans/external-id/{loanExternalId}/charges` | Loan Charges | Create a Loan Charge (no command provided) or Pay a charge (command=pay) | 07 | `T3-mirror` | ok |
| 454 | `DELETE` | `/v1/loans/external-id/{loanExternalId}/charges/external-id/{loanChargeExternalId}` | Loan Charges | Delete a Loan Charge | 07 | `T3-mirror` | ok |
| 455 | `GET` | `/v1/loans/external-id/{loanExternalId}/charges/external-id/{loanChargeExternalId}` | Loan Charges | Retrieve a Loan Charge | 07 | `T3-mirror` | ok |
| 456 | `POST` | `/v1/loans/external-id/{loanExternalId}/charges/external-id/{loanChargeExternalId}` | Loan Charges | Pay / Waive / Adjustment for Loan Charge | 07 | `T3-mirror` | ok |
| 457 | `PUT` | `/v1/loans/external-id/{loanExternalId}/charges/external-id/{loanChargeExternalId}` | Loan Charges | Update a Loan Charge | 07 | `T3-mirror` | ok |
| 458 | `GET` | `/v1/loans/external-id/{loanExternalId}/charges/template` | Loan Charges | Retrieve Loan Charges Template | 07 | `T3-mirror` | ok |
| 459 | `DELETE` | `/v1/loans/external-id/{loanExternalId}/charges/{loanChargeId}` | Loan Charges | Delete a Loan Charge | 07 | `T3-mirror` | ok |
| 460 | `GET` | `/v1/loans/external-id/{loanExternalId}/charges/{loanChargeId}` | Loan Charges | Retrieve a Loan Charge | 07 | `T3-mirror` | ok |
| 461 | `POST` | `/v1/loans/external-id/{loanExternalId}/charges/{loanChargeId}` | Loan Charges | Pay / Waive / Adjustment for Loan Charge | 07 | `T3-mirror` | ok |
| 462 | `PUT` | `/v1/loans/external-id/{loanExternalId}/charges/{loanChargeId}` | Loan Charges | Update a Loan Charge | 07 | `T3-mirror` | ok |
| 463 | `GET` | `/v1/loans/external-id/{loanExternalId}/deferredincome` | Loan Capitalized Income | Get the amortization details of Capitalized Income for a loan by external ID | 07 | `T3-mirror` | ok |
| 464 | `GET` | `/v1/loans/external-id/{loanExternalId}/delinquency-actions` | Loans | Retrieve delinquency actions related to the loan | 07 | `T3-mirror` | ok |
| 465 | `POST` | `/v1/loans/external-id/{loanExternalId}/delinquency-actions` | Loans | Adds a new delinquency action for a loan | 07 | `T3-mirror` | ok |
| 466 | `GET` | `/v1/loans/external-id/{loanExternalId}/delinquencytags` | Loans | Retrieve the Loan Delinquency Tag history using the Loan Id | 07 | `T3-mirror` | ok |
| 467 | `GET` | `/v1/loans/external-id/{loanExternalId}/interest-pauses` | Loan Interest Pause | Retrieve all interest pause periods for a loan using external ID | 07 | `T3-mirror` | ok |
| 468 | `POST` | `/v1/loans/external-id/{loanExternalId}/interest-pauses` | Loan Interest Pause | Create a new interest pause for a loan using external ID | 07 | `T3-mirror` | ok |
| 469 | `DELETE` | `/v1/loans/external-id/{loanExternalId}/interest-pauses/{variationId}` | Loan Interest Pause | Delete an interest pause period by external id | 07 | `T3-mirror` | ok |
| 470 | `PUT` | `/v1/loans/external-id/{loanExternalId}/interest-pauses/{variationId}` | Loan Interest Pause | Update an interest pause period by external id | 07 | `T3-mirror` | ok |
| 471 | `GET` | `/v1/loans/external-id/{loanExternalId}/originators` | Loan Originators | Retrieve originators for a loan by loan external ID | 07 | `T3-mirror` | ok |
| 472 | `DELETE` | `/v1/loans/external-id/{loanExternalId}/originators/external-id/{originatorExternalId}` | Loan Originators | Detach originator from loan by external IDs | 07 | `T3-mirror` | ok |
| 473 | `POST` | `/v1/loans/external-id/{loanExternalId}/originators/external-id/{originatorExternalId}` | Loan Originators | Attach originator to loan by external IDs | 07 | `T3-mirror` | ok |
| 474 | `DELETE` | `/v1/loans/external-id/{loanExternalId}/originators/{originatorId}` | Loan Originators | Detach originator from loan by loan external ID and originator ID | 07 | `T3-mirror` | ok |
| 475 | `POST` | `/v1/loans/external-id/{loanExternalId}/originators/{originatorId}` | Loan Originators | Attach originator to loan by loan external ID and originator ID | 07 | `T3-mirror` | ok |
| 476 | `GET` | `/v1/loans/external-id/{loanExternalId}/template` | Loans | Retrieve Loan Approval Template | 07 | `T3-mirror` | ok |
| 477 | `GET` | `/v1/loans/external-id/{loanExternalId}/transactions` | Loan Transactions | Retrieve Transactions | 07 | `T3-mirror` | ok |
| 478 | `POST` | `/v1/loans/external-id/{loanExternalId}/transactions` | Loan Transactions | Significant Loan Transactions | 07 | `T3-mirror` | ok |
| 479 | `GET` | `/v1/loans/external-id/{loanExternalId}/transactions/external-id/{externalTransactionId}` | Loan Transactions | Retrieve a Transaction Details | 07 | `T3-mirror` | ok |
| 480 | `POST` | `/v1/loans/external-id/{loanExternalId}/transactions/external-id/{externalTransactionId}` | Loan Transactions | Adjust a Transaction | 07 | `T3-mirror` | ok |
| 481 | `PUT` | `/v1/loans/external-id/{loanExternalId}/transactions/external-id/{transactionExternalId}` | Loan Transactions | Undo a Waive Charge Transaction | 07 | `T3-mirror` | ok |
| 482 | `GET` | `/v1/loans/external-id/{loanExternalId}/transactions/reage-preview` | Loan Transactions | Preview Re-Age Schedule | 07 | `T3-mirror` | ok |
| 483 | `GET` | `/v1/loans/external-id/{loanExternalId}/transactions/reamortization-preview` | Loan Transactions | Preview Re-amortized Schedule | 07 | `T3-mirror` | ok |
| 484 | `GET` | `/v1/loans/external-id/{loanExternalId}/transactions/template` | Loan Transactions | Retrieve Loan Transaction Template | 07 | `T3-mirror` | ok |
| 485 | `GET` | `/v1/loans/external-id/{loanExternalId}/transactions/{transactionId}` | Loan Transactions | Retrieve a Transaction Details | 07 | `T3-mirror` | ok |
| 486 | `POST` | `/v1/loans/external-id/{loanExternalId}/transactions/{transactionId}` | Loan Transactions | Adjust a Transaction | 07 | `T3-mirror` | ok |
| 487 | `PUT` | `/v1/loans/external-id/{loanExternalId}/transactions/{transactionId}` | Loan Transactions | Undo a Waive Charge Transaction | 07 | `T3-mirror` | ok |
| 488 | `GET` | `/v1/loans/glimAccount/{glimId}` | Loans | — | 07 | `T2` | ok |
| 489 | `POST` | `/v1/loans/glimAccount/{glimId}` | Loans | Approve GLIM Application / Undo GLIM Application Approval / Reject GLIM Application / Disburse Loan Disburse Loan To Savings Account / Undo Loan Disbursal | 07 | `T2` | ok |
| 490 | `GET` | `/v1/loans/is-catch-up-running` | Loan COB Catch Up | Retrieves whether Loan COB catch up is running | 07 | `T2` | ok |
| 491 | `POST` | `/v1/loans/loanreassignment` | Bulk Loans | — | 07 | `T1` | ok |
| 492 | `GET` | `/v1/loans/loanreassignment/template` | Bulk Loans | — | 07 | `T2-template` | ok |
| 493 | `GET` | `/v1/loans/locked` | Loan Account Lock | List locked loan accounts | 07 | `T1` | ok |
| 494 | `GET` | `/v1/loans/oldest-cob-closed` | Loan COB Catch Up | Retrieves the oldest COB processed loan | 07 | `T2` | ok |
| 495 | `GET` | `/v1/loans/repayments/downloadtemplate` | Loans | — | 07 | `T3-bulk` | ok |
| 496 | `POST` | `/v1/loans/repayments/uploadtemplate` | Loans | — | 07 | `T3-bulk` | ok |
| 497 | `GET` | `/v1/loans/template` | Loans | Retrieve Loan Details Template | 07 | `T2-template` | ok |
| 498 | `POST` | `/v1/loans/uploadtemplate` | Loans | — | 07 | `T3-bulk` | ok |
| 499 | `DELETE` | `/v1/loans/{loanId}` | Loans | Delete a Loan Application | 07 | `T2` | ok |
| 500 | `GET` | `/v1/loans/{loanId}` | Loans | Retrieve a Loan | 07 | `T1` | ok |
| 501 | `POST` | `/v1/loans/{loanId}` | Loans | Approve Loan Application / Recover Loan Guarantee / Undo Loan Application Approval / Assign a Loan Officer / Unassign a Loan Officer / Reject Loan Application / Applicant Withdraws from Loan Application / Disburse Loan Disburse Loan To Savings Account / Undo Loan Disbursal | 07 | `T1` | ok |
| 502 | `PUT` | `/v1/loans/{loanId}` | Loans | Modify a loan application | 07 | `T2` | ok |
| 503 | `GET` | `/v1/loans/{loanId}/approved-amount` | Loans | Collects and returns the approved amount modification history for a given loan | 07 | `T2` | ok |
| 504 | `PUT` | `/v1/loans/{loanId}/approved-amount` | Loans | Modifies the approved amount of the loan | 07 | `T2` | ok |
| 505 | `PUT` | `/v1/loans/{loanId}/available-disbursement-amount` | Loans | Modifies the available disbursement amount of the loan | 07 | `T2` | ok |
| 506 | `GET` | `/v1/loans/{loanId}/buydown-fees` | Loan Buy Down Fees | Get the amortization details of Buy Down fees for a loan | 07 | `T2` | ok |
| 507 | `GET` | `/v1/loans/{loanId}/buydown-fees/external-id/{loanTransactionExternalId}` | Loan Buy Down Fees | Retrieve a BuyDown Fees allocation data | 07 | `T3-mirror` | ok |
| 508 | `GET` | `/v1/loans/{loanId}/buydown-fees/{loanTransactionId}` | Loan Buy Down Fees | Retrieve a BuyDown Fees allocation data | 07 | `T2` | ok |
| 509 | `GET` | `/v1/loans/{loanId}/capitalized-incomes` | Loan Capitalized Income | Fetch the Capitalized Income related informations | 07 | `T1` | ok |
| 510 | `GET` | `/v1/loans/{loanId}/capitalized-incomes/external-id/{loanTransactionExternalId}` | Loan Capitalized Income | Retrieve a capitalized income allocation data | 07 | `T3-mirror` | ok |
| 511 | `GET` | `/v1/loans/{loanId}/capitalized-incomes/{loanTransactionId}` | Loan Capitalized Income | Retrieve a capitalized income allocation data | 07 | `T2` | ok |
| 512 | `GET` | `/v1/loans/{loanId}/charges` | Loan Charges | List Loan Charges | 07 | `T2` | ok |
| 513 | `POST` | `/v1/loans/{loanId}/charges` | Loan Charges | Create a Loan Charge (no command provided) or Pay a charge (command=pay) | 07 | `T1` | ok |
| 514 | `DELETE` | `/v1/loans/{loanId}/charges/external-id/{loanChargeExternalId}` | Loan Charges | Delete a Loan Charge | 07 | `T3-mirror` | ok |
| 515 | `GET` | `/v1/loans/{loanId}/charges/external-id/{loanChargeExternalId}` | Loan Charges | Retrieve a Loan Charge | 07 | `T3-mirror` | ok |
| 516 | `POST` | `/v1/loans/{loanId}/charges/external-id/{loanChargeExternalId}` | Loan Charges | Pay / Waive / Adjustment for Loan Charge | 07 | `T3-mirror` | ok |
| 517 | `PUT` | `/v1/loans/{loanId}/charges/external-id/{loanChargeExternalId}` | Loan Charges | Update a Loan Charge | 07 | `T3-mirror` | ok |
| 518 | `GET` | `/v1/loans/{loanId}/charges/template` | Loan Charges | Retrieve Loan Charges Template | 07 | `T2-template` | ok |
| 519 | `DELETE` | `/v1/loans/{loanId}/charges/{loanChargeId}` | Loan Charges | Delete a Loan Charge | 07 | `T2` | ok |
| 520 | `GET` | `/v1/loans/{loanId}/charges/{loanChargeId}` | Loan Charges | Retrieve a Loan Charge | 07 | `T2` | ok |
| 521 | `POST` | `/v1/loans/{loanId}/charges/{loanChargeId}` | Loan Charges | Pay / Waive / Adjustment for Loan Charge | 07 | `T2` | ok |
| 522 | `PUT` | `/v1/loans/{loanId}/charges/{loanChargeId}` | Loan Charges | Update a Loan Charge | 07 | `T2` | ok |
| 523 | `GET` | `/v1/loans/{loanId}/collaterals` | Loan Collateral | List Loan Collaterals | 07 | `T2` | ok |
| 524 | `POST` | `/v1/loans/{loanId}/collaterals` | Loan Collateral | Create a Collateral | 07 | `T1` | ok |
| 525 | `GET` | `/v1/loans/{loanId}/collaterals/template` | Loan Collateral | Retrieve Collateral Details Template | 07 | `T2-template` | ok |
| 526 | `DELETE` | `/v1/loans/{loanId}/collaterals/{collateralId}` | Loan Collateral | Remove a Collateral | 07 | `T2` | ok |
| 527 | `GET` | `/v1/loans/{loanId}/collaterals/{collateralId}` | Loan Collateral | Retrieve a Collateral | 07 | `T2` | ok |
| 528 | `PUT` | `/v1/loans/{loanId}/collaterals/{collateralId}` | Loan Collateral | Update a Collateral | 07 | `T2` | ok |
| 529 | `GET` | `/v1/loans/{loanId}/deferredincome` | Loan Capitalized Income | Fetch the Capitalized Income related informations | 07 | `T2` | ok |
| 530 | `GET` | `/v1/loans/{loanId}/delinquency-actions` | Loans | Retrieve delinquency actions related to the loan | 07 | `T2` | ok |
| 531 | `POST` | `/v1/loans/{loanId}/delinquency-actions` | Loans | Adds a new delinquency action for a loan | 07 | `T2` | ok |
| 532 | `GET` | `/v1/loans/{loanId}/delinquencytags` | Loans | Retrieve the Loan Delinquency Tag history using the Loan Id | 07 | `T2` | ok |
| 533 | `PUT` | `/v1/loans/{loanId}/disbursements/editDisbursements` | Loan Disbursement Details | — | 07 | `T2` | ok |
| 534 | `GET` | `/v1/loans/{loanId}/disbursements/{disbursementId}` | Loan Disbursement Details | — | 07 | `T2` | ok |
| 535 | `PUT` | `/v1/loans/{loanId}/disbursements/{disbursementId}` | Loan Disbursement Details | — | 07 | `T2` | ok |
| 536 | `GET` | `/v1/loans/{loanId}/guarantors` | Guarantors | — | 07 | `T2` | ok |
| 537 | `POST` | `/v1/loans/{loanId}/guarantors` | Guarantors | — | 07 | `T1` | ok |
| 538 | `GET` | `/v1/loans/{loanId}/guarantors/accounts/template` | Guarantors | — | 07 | `T2-template` | ok |
| 539 | `GET` | `/v1/loans/{loanId}/guarantors/downloadtemplate` | Guarantors | — | 07 | `T3-bulk` | ok |
| 540 | `GET` | `/v1/loans/{loanId}/guarantors/template` | Guarantors | — | 07 | `T2-template` | ok |
| 541 | `POST` | `/v1/loans/{loanId}/guarantors/uploadtemplate` | Guarantors | — | 07 | `T3-bulk` | ok |
| 542 | `DELETE` | `/v1/loans/{loanId}/guarantors/{guarantorId}` | Guarantors | — | 07 | `T2` | ok |
| 543 | `GET` | `/v1/loans/{loanId}/guarantors/{guarantorId}` | Guarantors | — | 07 | `T2` | ok |
| 544 | `PUT` | `/v1/loans/{loanId}/guarantors/{guarantorId}` | Guarantors | — | 07 | `T2` | ok |
| 545 | `GET` | `/v1/loans/{loanId}/interest-pauses` | Loan Interest Pause | Retrieve all interest pause periods for a loan | 07 | `T2` | ok |
| 546 | `POST` | `/v1/loans/{loanId}/interest-pauses` | Loan Interest Pause | Create a new interest pause period for a loan | 07 | `T1` | ok |
| 547 | `DELETE` | `/v1/loans/{loanId}/interest-pauses/{variationId}` | Loan Interest Pause | Delete an interest pause period | 07 | `T2` | ok |
| 548 | `PUT` | `/v1/loans/{loanId}/interest-pauses/{variationId}` | Loan Interest Pause | Update an interest pause period | 07 | `T2` | ok |
| 549 | `GET` | `/v1/loans/{loanId}/originators` | Loan Originators | Retrieve originators for a loan by loan ID | 07 | `T2` | ok |
| 550 | `DELETE` | `/v1/loans/{loanId}/originators/external-id/{originatorExternalId}` | Loan Originators | Detach originator from loan by loan ID and originator external ID | 07 | `T3-mirror` | ok |
| 551 | `POST` | `/v1/loans/{loanId}/originators/external-id/{originatorExternalId}` | Loan Originators | Attach originator to loan by loan ID and originator external ID | 07 | `T3-mirror` | ok |
| 552 | `DELETE` | `/v1/loans/{loanId}/originators/{originatorId}` | Loan Originators | Detach originator from loan by IDs | 07 | `T2` | ok |
| 553 | `POST` | `/v1/loans/{loanId}/originators/{originatorId}` | Loan Originators | Attach originator to loan by IDs | 07 | `T2` | ok |
| 554 | `GET` | `/v1/loans/{loanId}/postdatedchecks` | repayment with post dated checks | Get All Post Dated Checks | 07 | `T2` | ok |
| 555 | `GET` | `/v1/loans/{loanId}/postdatedchecks/{installmentId}` | repayment with post dated checks | Get Post Dated Check | 07 | `T2` | ok |
| 556 | `DELETE` | `/v1/loans/{loanId}/postdatedchecks/{postDatedCheckId}` | repayment with post dated checks | Delete Post Dated Check | 07 | `T2` | ok |
| 557 | `PUT` | `/v1/loans/{loanId}/postdatedchecks/{postDatedCheckId}` | repayment with post dated checks | Update Post Dated Check, Bounced Check | 07 | `T2` | ok |
| 558 | `POST` | `/v1/loans/{loanId}/schedule` | Loan Rescheduling | Calculate loan repayment schedule based on Loan term variations / Updates loan repayment schedule based on Loan term variations / Updates loan repayment schedule by removing Loan term variations | 07 | `T2` | ok |
| 559 | `GET` | `/v1/loans/{loanId}/template` | Loans | Retrieve Loan Approval Template | 07 | `T2-template` | ok |
| 560 | `GET` | `/v1/loans/{loanId}/transactions` | Loan Transactions | Retrieve Transactions | 07 | `T1` | ok |
| 561 | `POST` | `/v1/loans/{loanId}/transactions` | Loan Transactions | Significant Loan Transactions | 07 | `T1` | ok |
| 562 | `GET` | `/v1/loans/{loanId}/transactions/external-id/{externalTransactionId}` | Loan Transactions | Retrieve a Transaction Details | 07 | `T3-mirror` | ok |
| 563 | `POST` | `/v1/loans/{loanId}/transactions/external-id/{externalTransactionId}` | Loan Transactions | Adjust a Transaction | 07 | `T3-mirror` | ok |
| 564 | `PUT` | `/v1/loans/{loanId}/transactions/external-id/{transactionExternalId}` | Loan Transactions | Undo a Waive Charge Transaction | 07 | `T3-mirror` | ok |
| 565 | `GET` | `/v1/loans/{loanId}/transactions/reage-preview` | Loan Transactions | Preview Re-Age Schedule | 07 | `T2` | ok |
| 566 | `GET` | `/v1/loans/{loanId}/transactions/reamortization-preview` | Loan Transactions | Preview Re-Amortized Schedule | 07 | `T2` | ok |
| 567 | `GET` | `/v1/loans/{loanId}/transactions/template` | Loan Transactions | Retrieve Loan Transaction Template | 07 | `T2-template` | ok |
| 568 | `GET` | `/v1/loans/{loanId}/transactions/{transactionId}` | Loan Transactions | Retrieve a Transaction Details | 07 | `T2` | ok |
| 569 | `POST` | `/v1/loans/{loanId}/transactions/{transactionId}` | Loan Transactions | Adjust a Transaction | 07 | `T2` | ok |
| 570 | `PUT` | `/v1/loans/{loanId}/transactions/{transactionId}` | Loan Transactions | Undo a Waive Charge Transaction | 07 | `T2` | ok |
| 571 | `POST` | `/v1/payoff-schedule-preview` | Payoff Schedule Preview | Compute a payoff schedule preview | 07 | `T1` | ok |
| 572 | `GET` | `/v1/rescheduleloans` | Reschedule Loans | Retrieve all reschedule requests | 07 | `T2` | ok |
| 573 | `POST` | `/v1/rescheduleloans` | Reschedule Loans | Create loan reschedule request | 07 | `T1` | ok |
| 574 | `GET` | `/v1/rescheduleloans/template` | Reschedule Loans | Retrieve all reschedule loan reasons | 07 | `T2-template` | ok |
| 575 | `GET` | `/v1/rescheduleloans/{scheduleId}` | Reschedule Loans | Retrieve loan reschedule request by schedule id | 07 | `T2` | ok |
| 576 | `POST` | `/v1/rescheduleloans/{scheduleId}` | Reschedule Loans | Update loan reschedule request | 07 | `T2` | ok |
| 577 | `GET` | `/v1/accountingrules` | Accounting Rules | Retrieve Accounting Rules | 08 | `T1` | ok |
| 578 | `POST` | `/v1/accountingrules` | Accounting Rules | Create/Define a Accounting rule | 08 | `T1` | ok |
| 579 | `GET` | `/v1/accountingrules/template` | Accounting Rules | Retrieve Accounting Rule Details Template | 08 | `T2-template` | ok |
| 580 | `DELETE` | `/v1/accountingrules/{accountingRuleId}` | Accounting Rules | Delete a Accounting Rule | 08 | `T2` | ok |
| 581 | `GET` | `/v1/accountingrules/{accountingRuleId}` | Accounting Rules | Retrieve a Accounting rule | 08 | `T2` | ok |
| 582 | `PUT` | `/v1/accountingrules/{accountingRuleId}` | Accounting Rules | Update a Accounting Rule | 08 | `T2` | ok |
| 583 | `GET` | `/v1/financialactivityaccounts` | Mapping Financial Activities to Accounts | List Financial Activities to Accounts Mappings | 08 | `T1` | ok |
| 584 | `POST` | `/v1/financialactivityaccounts` | Mapping Financial Activities to Accounts | Create a new Financial Activity to Accounts Mapping | 08 | `T2` | ok |
| 585 | `GET` | `/v1/financialactivityaccounts/template` | Mapping Financial Activities to Accounts | — | 08 | `T2-template` | ok |
| 586 | `DELETE` | `/v1/financialactivityaccounts/{mappingId}` | Mapping Financial Activities to Accounts | Delete a Financial Activity to Account Mapping | 08 | `T2` | ok |
| 587 | `GET` | `/v1/financialactivityaccounts/{mappingId}` | Mapping Financial Activities to Accounts | Retrieve a Financial Activity to Account Mapping
 | 08 | `T2` | ok |
| 588 | `PUT` | `/v1/financialactivityaccounts/{mappingId}` | Mapping Financial Activities to Accounts | Update a Financial Activity to Account Mapping | 08 | `T2` | ok |
| 589 | `GET` | `/v1/glaccounts` | General Ledger Account | List General Ledger Account | 08 | `T1` | ok |
| 590 | `POST` | `/v1/glaccounts` | General Ledger Account | Create a General Ledger Account | 08 | `T1` | ok |
| 591 | `GET` | `/v1/glaccounts/downloadtemplate` | General Ledger Account | — | 08 | `T3-bulk` | ok |
| 592 | `GET` | `/v1/glaccounts/template` | General Ledger Account | Retrieve GL Accounts Template | 08 | `T2-template` | ok |
| 593 | `POST` | `/v1/glaccounts/uploadtemplate` | General Ledger Account | — | 08 | `T3-bulk` | ok |
| 594 | `DELETE` | `/v1/glaccounts/{glAccountId}` | General Ledger Account | Delete a GL Account | 08 | `T2` | ok |
| 595 | `GET` | `/v1/glaccounts/{glAccountId}` | General Ledger Account | Retrieve a General Ledger Account | 08 | `T1` | ok |
| 596 | `PUT` | `/v1/glaccounts/{glAccountId}` | General Ledger Account | Update a GL Account | 08 | `T2` | ok |
| 597 | `GET` | `/v1/glclosures` | Accounting Closure | List Accounting closures | 08 | `T2` | ok |
| 598 | `POST` | `/v1/glclosures` | Accounting Closure | Create an Accounting Closure | 08 | `T1` | ok |
| 599 | `DELETE` | `/v1/glclosures/{glClosureId}` | Accounting Closure | Delete an accounting closure | 08 | `T2` | ok |
| 600 | `GET` | `/v1/glclosures/{glClosureId}` | Accounting Closure | Retrieve an Accounting Closure | 08 | `T2` | ok |
| 601 | `PUT` | `/v1/glclosures/{glClosureId}` | Accounting Closure | Update an Accounting closure | 08 | `T2` | ok |
| 602 | `GET` | `/v1/journalentries` | Journal Entries | List Journal Entries | 08 | `T1` | ok |
| 603 | `POST` | `/v1/journalentries` | Journal Entries | Create "Balanced" Journal Entries | 08 | `T1` | ok |
| 604 | `GET` | `/v1/journalentries/downloadtemplate` | Journal Entries | Download journal entries template | 08 | `T3-bulk` | ok |
| 605 | `GET` | `/v1/journalentries/openingbalance` | Journal Entries | Retrieve Opening Balance | 08 | `T2` | ok |
| 606 | `GET` | `/v1/journalentries/provisioning` | Journal Entries | Retrieve Journal Entries for Provisioning | 08 | `T2` | ok |
| 607 | `POST` | `/v1/journalentries/uploadtemplate` | Journal Entries | Upload journal entries template | 08 | `T3-bulk` | ok |
| 608 | `GET` | `/v1/journalentries/{journalEntryId}` | Journal Entries | Retrieve a single Entry | 08 | `T1` | ok |
| 609 | `POST` | `/v1/journalentries/{transactionId}` | Journal Entries | Update Running balances for Journal Entries | 08 | `T1` | ok |
| 610 | `GET` | `/v1/provisioningcategory` | Provisioning Category | — | 08 | `T2` | ok |
| 611 | `POST` | `/v1/provisioningcategory` | Provisioning Category | — | 08 | `T2` | ok |
| 612 | `DELETE` | `/v1/provisioningcategory/{categoryId}` | Provisioning Category | — | 08 | `T2` | ok |
| 613 | `PUT` | `/v1/provisioningcategory/{categoryId}` | Provisioning Category | — | 08 | `T2` | ok |
| 614 | `GET` | `/v1/provisioningcriteria` | Provisioning Criteria | Retrieves all created Provisioning Criterias | 08 | `T1` | ok |
| 615 | `POST` | `/v1/provisioningcriteria` | Provisioning Criteria | Create a new Provisioning Criteria | 08 | `T2` | ok |
| 616 | `GET` | `/v1/provisioningcriteria/template` | Provisioning Criteria | — | 08 | `T2-template` | ok |
| 617 | `DELETE` | `/v1/provisioningcriteria/{criteriaId}` | Provisioning Criteria | Deletes Provisioning Criteria | 08 | `T2` | ok |
| 618 | `GET` | `/v1/provisioningcriteria/{criteriaId}` | Provisioning Criteria | Retrieves a Provisioning Criteria | 08 | `T2` | ok |
| 619 | `PUT` | `/v1/provisioningcriteria/{criteriaId}` | Provisioning Criteria | Updates a new Provisioning Criteria | 08 | `T2` | ok |
| 620 | `GET` | `/v1/provisioningentries` | Provisioning Entries | List all Provisioning Entries Metadata | 08 | `T2` | ok |
| 621 | `POST` | `/v1/provisioningentries` | Provisioning Entries | Create new Provisioning Entries | 08 | `T1` | ok |
| 622 | `GET` | `/v1/provisioningentries/entries` | Provisioning Entries | Retrieve Provisioning Entries Loan Products Given a Query | 08 | `T2` | ok |
| 623 | `GET` | `/v1/provisioningentries/{entryId}` | Provisioning Entries | Retrieves a Provisioning Entry Metadata | 08 | `T2` | ok |
| 624 | `POST` | `/v1/provisioningentries/{entryId}` | Provisioning Entries | Recreates Provisioning Entry | 08 | `T2` | ok |
| 625 | `POST` | `/v1/runaccruals` | Periodic Accrual Accounting | Executes Periodic Accrual Accounting | 08 | `T1` | ok |
| 626 | `GET` | `/application.wadl` | — | — | 09 | `T2` | ok |
| 627 | `GET` | `/application.wadl/{path}` | — | — | 09 | `T2` | ok |
| 628 | `GET` | `/v1/adhocquery` | AdhocQuery Api | — | 09 | `T2` | ok |
| 629 | `POST` | `/v1/adhocquery` | AdhocQuery Api | — | 09 | `T2` | ok |
| 630 | `GET` | `/v1/adhocquery/template` | AdhocQuery Api | — | 09 | `T2-template` | ok |
| 631 | `DELETE` | `/v1/adhocquery/{adHocId}` | AdhocQuery Api | — | 09 | `T2` | ok |
| 632 | `GET` | `/v1/adhocquery/{adHocId}` | AdhocQuery Api | — | 09 | `T2` | ok |
| 633 | `PUT` | `/v1/adhocquery/{adHocId}` | AdhocQuery Api | — | 09 | `T2` | ok |
| 634 | `GET` | `/v1/audits` | Audits | List Audits | 09 | `T1` | ok |
| 635 | `GET` | `/v1/audits/searchtemplate` | Audits | Audit Search Template | 09 | `T2` | ok |
| 636 | `GET` | `/v1/audits/{auditId}` | Audits | Retrieve an Audit Entry | 09 | `T2` | ok |
| 637 | `POST` | `/v1/batches` | Batch API | Batch requests in a single transaction | 09 | `T1` | ok |
| 638 | `GET` | `/v1/datatables` | Data Tables | List Data Tables | 09 | `T1` | ok |
| 639 | `POST` | `/v1/datatables` | Data Tables | Create Data Table | 09 | `T2` | ok |
| 640 | `POST` | `/v1/datatables/deregister/{datatable}` | Data Tables | Deregister Data Table | 09 | `T2` | ok |
| 641 | `POST` | `/v1/datatables/register/{datatable}/{apptable}` | Data Tables | Register Data Table | 09 | `T2` | ok |
| 642 | `DELETE` | `/v1/datatables/{datatableName}` | Data Tables | Delete Data Table | 09 | `T2` | ok |
| 643 | `PUT` | `/v1/datatables/{datatableName}` | Data Tables | Update Data Table | 09 | `T2` | ok |
| 644 | `GET` | `/v1/datatables/{datatable}` | Data Tables | Retrieve Data Table Details | 09 | `T2` | ok |
| 645 | `GET` | `/v1/datatables/{datatable}/query` | Data Tables | Query Data Table values | 09 | `T2` | ok |
| 646 | `POST` | `/v1/datatables/{datatable}/query` | Data Tables | Query Data Table values | 09 | `T2` | ok |
| 647 | `DELETE` | `/v1/datatables/{datatable}/{apptableId}` | Data Tables | Delete Entry(s) in Data Table | 09 | `T2` | ok |
| 648 | `GET` | `/v1/datatables/{datatable}/{apptableId}` | Data Tables | Retrieve Entry(s) from Data Table | 09 | `T2` | ok |
| 649 | `POST` | `/v1/datatables/{datatable}/{apptableId}` | Data Tables | Create Entry in Data Table | 09 | `T1` | ok |
| 650 | `PUT` | `/v1/datatables/{datatable}/{apptableId}` | Data Tables | Update Entry in Data Table (One to One) | 09 | `T2` | ok |
| 651 | `DELETE` | `/v1/datatables/{datatable}/{apptableId}/{datatableId}` | Data Tables | Delete Entry in Datatable (One to Many) | 09 | `T2` | ok |
| 652 | `GET` | `/v1/datatables/{datatable}/{apptableId}/{datatableId}` | Data Tables | Retrieve Entry from Data Table (One to Many) | 09 | `T2` | ok |
| 653 | `PUT` | `/v1/datatables/{datatable}/{apptableId}/{datatableId}` | Data Tables | Update Entry in Data Table (One to Many) | 09 | `T2` | ok |
| 654 | `GET` | `/v1/email` | — | List all email messages | 09 | `T1` | ok |
| 655 | `POST` | `/v1/email` | — | Create an email message | 09 | `T2` | ok |
| 656 | `GET` | `/v1/email/campaign` | — | List all email campaigns | 09 | `T2` | ok |
| 657 | `POST` | `/v1/email/campaign` | — | Create an email campaign | 09 | `T2` | ok |
| 658 | `POST` | `/v1/email/campaign/preview` | — | Preview email campaign message | 09 | `T2` | ok |
| 659 | `GET` | `/v1/email/campaign/template` | — | Retrieve email campaign template | 09 | `T2-template` | ok |
| 660 | `GET` | `/v1/email/campaign/template/{resourceId}` | — | Retrieve an email campaign template detail by ID | 09 | `T2` | ok |
| 661 | `DELETE` | `/v1/email/campaign/{resourceId}` | — | Delete an email campaign | 09 | `T2` | ok |
| 662 | `GET` | `/v1/email/campaign/{resourceId}` | — | Retrieve an email campaign | 09 | `T2` | ok |
| 663 | `POST` | `/v1/email/campaign/{resourceId}` | — | Activate, close, or reactivate an email campaign | 09 | `T2` | ok |
| 664 | `PUT` | `/v1/email/campaign/{resourceId}` | — | Update an email campaign | 09 | `T2` | ok |
| 665 | `GET` | `/v1/email/configuration` | — | List all email configurations | 09 | `T2` | ok |
| 666 | `PUT` | `/v1/email/configuration` | — | Update email configuration | 09 | `T1` | ok |
| 667 | `GET` | `/v1/email/failedEmail` | — | Retrieve failed email messages | 09 | `T2` | ok |
| 668 | `GET` | `/v1/email/messageByStatus` | — | Retrieve email messages by status | 09 | `T2` | ok |
| 669 | `GET` | `/v1/email/pendingEmail` | — | Retrieve pending email messages | 09 | `T2` | ok |
| 670 | `GET` | `/v1/email/sentEmail` | — | Retrieve sent email messages | 09 | `T2` | ok |
| 671 | `DELETE` | `/v1/email/{resourceId}` | — | Delete an email message | 09 | `T2` | ok |
| 672 | `GET` | `/v1/email/{resourceId}` | — | Retrieve an email message | 09 | `T2` | ok |
| 673 | `PUT` | `/v1/email/{resourceId}` | — | Update an email message | 09 | `T2` | ok |
| 674 | `GET` | `/v1/entityDatatableChecks` | Entity Data Table | List Entity-Datatable Checks | 09 | `T2` | ok |
| 675 | `POST` | `/v1/entityDatatableChecks` | Entity Data Table | Create Entity-Datatable Checks | 09 | `T2` | ok |
| 676 | `GET` | `/v1/entityDatatableChecks/template` | Entity Data Table | Retrieve Entity-Datatable Checks Template | 09 | `T2-template` | ok |
| 677 | `DELETE` | `/v1/entityDatatableChecks/{entityDatatableCheckId}` | Entity Data Table | Delete Entity-Datatable Checks | 09 | `T2` | ok |
| 678 | `GET` | `/v1/externalevents/configuration` | External event configuration | List all external event configurations | 09 | `T2` | ok |
| 679 | `PUT` | `/v1/externalevents/configuration` | External event configuration | Enable/Disable external events posting | 09 | `T2` | ok |
| 680 | `GET` | `/v1/externalservice/{servicename}` | External Services | Retrieve External Services Configuration | 09 | `T2` | cần cấu hình |
| 681 | `PUT` | `/v1/externalservice/{servicename}` | External Services | Update External Service | 09 | `T2` | cần cấu hình |
| 682 | `GET` | `/v1/hooks` | Hooks | Retrieve Hooks | 09 | `T1` | cần cấu hình |
| 683 | `POST` | `/v1/hooks` | Hooks | Create a Hook | 09 | `T1` | cần cấu hình |
| 684 | `GET` | `/v1/hooks/template` | Hooks | Retrieve Hooks Template | 09 | `T2-template` | cần cấu hình |
| 685 | `DELETE` | `/v1/hooks/{hookId}` | Hooks | Delete a Hook | 09 | `T2` | cần cấu hình |
| 686 | `GET` | `/v1/hooks/{hookId}` | Hooks | Retrieve a Hook | 09 | `T2` | cần cấu hình |
| 687 | `PUT` | `/v1/hooks/{hookId}` | Hooks | Update a Hook | 09 | `T2` | cần cấu hình |
| 688 | `GET` | `/v1/imports` | Bulk Import | — | 09 | `T2` | ok |
| 689 | `GET` | `/v1/imports/downloadOutputTemplate` | Bulk Import | — | 09 | `T2` | ok |
| 690 | `GET` | `/v1/imports/getOutputTemplateLocation` | Bulk Import | — | 09 | `T2` | ok |
| 691 | `GET` | `/v1/internal/client/{clientId}/audit` | — | Get internal client audit fields | 09 | `T3-internal` | ok |
| 692 | `POST` | `/v1/internal/cob/fast-forward-cob-date-of-loan/{loanId}` | Internal COB | — | 09 | `T3-internal` | cần cấu hình |
| 693 | `POST` | `/v1/internal/cob/loan-reprocess/{loanId}` | Internal COB | — | 09 | `T3-internal` | cần cấu hình |
| 694 | `GET` | `/v1/internal/cob/partitions/{partitionSize}` | Internal COB | — | 09 | `T3-internal` | cần cấu hình |
| 695 | `PUT` | `/v1/internal/configurations/name/{configName}/value/{configValue}` | — | Update internal global configuration | 09 | `T3-internal` | ok |
| 696 | `DELETE` | `/v1/internal/externalevents` | — | — | 09 | `T3-internal` | ok |
| 697 | `GET` | `/v1/internal/externalevents` | — | — | 09 | `T3-internal` | ok |
| 698 | `GET` | `/v1/internal/loan/maxTransactionDateOfActiveLoan` | — | — | 09 | `T3-internal` | ok |
| 699 | `GET` | `/v1/internal/loan/status/{statusId}` | — | — | 09 | `T3-internal` | ok |
| 700 | `GET` | `/v1/internal/loan/{loanId}/advanced-payment-allocation-rules` | — | — | 09 | `T3-internal` | ok |
| 701 | `GET` | `/v1/internal/loan/{loanId}/audit` | — | — | 09 | `T3-internal` | ok |
| 702 | `GET` | `/v1/internal/loan/{loanId}/transaction/{transactionId}/audit` | — | — | 09 | `T3-internal` | ok |
| 703 | `GET` | `/v1/internal/savingsaccounts/status/{statusId}` | — | — | 09 | `T3-internal` | ok |
| 704 | `GET` | `/v1/makercheckers` | Maker Checker (or 4-eye) functionality | List Maker Checker Entries | 09 | `T1` | ok |
| 705 | `GET` | `/v1/makercheckers/searchtemplate` | Maker Checker (or 4-eye) functionality | Maker Checker Search Template | 09 | `T2` | ok |
| 706 | `DELETE` | `/v1/makercheckers/{auditId}` | Maker Checker (or 4-eye) functionality | Delete Maker Checker Entry | 09 | `T2` | ok |
| 707 | `POST` | `/v1/makercheckers/{auditId}` | Maker Checker (or 4-eye) functionality | Approve Maker Checker Entry / Reject Maker Checker Entry | 09 | `T1` | ok |
| 708 | `GET` | `/v1/notifications` | Notification | Retrieve all Notifications | 09 | `T1` | cần cấu hình |
| 709 | `PUT` | `/v1/notifications` | Notification | Update Notification Read Status | 09 | `T2` | cần cấu hình |
| 710 | `GET` | `/v1/officetransactions` | — | — | 09 | `T2` | ok |
| 711 | `POST` | `/v1/officetransactions` | — | — | 09 | `T2` | ok |
| 712 | `GET` | `/v1/officetransactions/template` | — | — | 09 | `T2-template` | ok |
| 713 | `DELETE` | `/v1/officetransactions/{transactionId}` | — | — | 09 | `T2` | ok |
| 714 | `GET` | `/v1/reportmailingjobrunhistory` | List Report Mailing Job History | List Report Mailing Job History | 09 | `T2` | ok |
| 715 | `GET` | `/v1/reportmailingjobs` | Report Mailing Jobs | List Report Mailing Jobs | 09 | `T2` | ok |
| 716 | `POST` | `/v1/reportmailingjobs` | Report Mailing Jobs | Create a Report Mailing Job | 09 | `T2` | ok |
| 717 | `GET` | `/v1/reportmailingjobs/template` | Report Mailing Jobs | Retrieve Report Mailing Job Details Template | 09 | `T2-template` | ok |
| 718 | `DELETE` | `/v1/reportmailingjobs/{entityId}` | Report Mailing Jobs | Delete a Report Mailing Job | 09 | `T2` | ok |
| 719 | `GET` | `/v1/reportmailingjobs/{entityId}` | Report Mailing Jobs | Retrieve a Report Mailing Job | 09 | `T2` | ok |
| 720 | `PUT` | `/v1/reportmailingjobs/{entityId}` | Report Mailing Jobs | Update a Report Mailing Job
 | 09 | `T2` | ok |
| 721 | `GET` | `/v1/reports` | Reports | List Reports | 09 | `T1` | ok |
| 722 | `POST` | `/v1/reports` | Reports | Create a Report | 09 | `T2` | ok |
| 723 | `GET` | `/v1/reports/template` | Reports | Retrieve Report Template | 09 | `T2-template` | ok |
| 724 | `DELETE` | `/v1/reports/{id}` | Reports | Delete a Report | 09 | `T2` | ok |
| 725 | `GET` | `/v1/reports/{id}` | Reports | Retrieve a Report
 | 09 | `T2` | ok |
| 726 | `PUT` | `/v1/reports/{id}` | Reports | Update a Report | 09 | `T2` | ok |
| 727 | `GET` | `/v1/runreports/availableExports/{reportName}` | Run Reports | Return all available export types for the specific report | 09 | `T2` | cần cấu hình |
| 728 | `GET` | `/v1/runreports/{reportName}` | Run Reports | Run a predefined report | 09 | `T1` | cần cấu hình |
| 729 | `GET` | `/v1/sms` | SMS | List all SMS messages | 09 | `T1` | cần cấu hình |
| 730 | `POST` | `/v1/sms` | SMS | Create a SMS message | 09 | `T2` | cần cấu hình |
| 731 | `GET` | `/v1/sms/{campaignId}/messageByStatus` | SMS | Retrieve SMS messages by status | 09 | `T2` | cần cấu hình |
| 732 | `DELETE` | `/v1/sms/{resourceId}` | SMS | Delete a SMS message | 09 | `T2` | cần cấu hình |
| 733 | `GET` | `/v1/sms/{resourceId}` | SMS | Retrieve a SMS message | 09 | `T2` | cần cấu hình |
| 734 | `PUT` | `/v1/sms/{resourceId}` | SMS | Update a SMS message | 09 | `T2` | cần cấu hình |
| 735 | `GET` | `/v1/smscampaigns` | — | List SMS Campaigns | 09 | `T2` | ok |
| 736 | `POST` | `/v1/smscampaigns` | — | Create a SMS Campaign | 09 | `T1` | ok |
| 737 | `POST` | `/v1/smscampaigns/preview` | — | Preview SMS Campaign message | 09 | `T2` | ok |
| 738 | `GET` | `/v1/smscampaigns/template` | — | Retrieve a SMS Campaign | 09 | `T2-template` | ok |
| 739 | `DELETE` | `/v1/smscampaigns/{campaignId}` | — | Delete a SMS Campaign | 09 | `T2` | ok |
| 740 | `POST` | `/v1/smscampaigns/{campaignId}` | — | SMS Campaign | 09 | `T2` | ok |
| 741 | `PUT` | `/v1/smscampaigns/{campaignId}` | — | Update a Campaign | 09 | `T2` | ok |
| 742 | `GET` | `/v1/smscampaigns/{resourceId}` | — | Retrieve a SMS Campaign | 09 | `T2` | ok |
| 743 | `GET` | `/v1/survey` | Survey | Retrieve surveys | 09 | `T2` | ok |
| 744 | `PUT` | `/v1/survey/register/{surveyName}/{apptable}` | Survey | — | 09 | `T2` | ok |
| 745 | `GET` | `/v1/survey/{surveyName}` | Survey | Retrieve survey | 09 | `T2` | ok |
| 746 | `POST` | `/v1/survey/{surveyName}/{apptableId}` | Survey | Create an entry in the survey table | 09 | `T2` | ok |
| 747 | `GET` | `/v1/survey/{surveyName}/{clientId}` | Survey | — | 09 | `T2` | ok |
| 748 | `GET` | `/v1/survey/{surveyName}/{clientId}/{entryId}` | Survey | — | 09 | `T2` | ok |
| 749 | `DELETE` | `/v1/survey/{surveyName}/{clientId}/{fulfilledId}` | Survey | — | 09 | `T2` | ok |
| 750 | `GET` | `/v1/surveys` | Spm-Surveys | List all Surveys | 09 | `T2` | ok |
| 751 | `POST` | `/v1/surveys` | Spm-Surveys | Create a Survey | 09 | `T2` | ok |
| 752 | `GET` | `/v1/surveys/{id}` | Spm-Surveys | Retrieve a Survey | 09 | `T2` | ok |
| 753 | `POST` | `/v1/surveys/{id}` | Spm-Surveys | Deactivate Survey | 09 | `T2` | ok |
| 754 | `PUT` | `/v1/surveys/{id}` | Spm-Surveys | — | 09 | `T2` | ok |
| 755 | `GET` | `/v1/surveys/{surveyId}/lookuptables` | SPM API - LookUp Table | List all Lookup Table entries | 09 | `T2` | ok |
| 756 | `POST` | `/v1/surveys/{surveyId}/lookuptables` | SPM API - LookUp Table | Create a Lookup Table entry | 09 | `T2` | ok |
| 757 | `GET` | `/v1/surveys/{surveyId}/lookuptables/{key}` | SPM API - LookUp Table | Retrieve a Lookup Table entry | 09 | `T2` | ok |
| 758 | `GET` | `/v1/tellers` | Teller Cash Management | List all tellers | 09 | `T2` | ok |
| 759 | `POST` | `/v1/tellers` | Teller Cash Management | Create teller | 09 | `T1` | ok |
| 760 | `DELETE` | `/v1/tellers/{tellerId}` | Teller Cash Management | Delete teller | 09 | `T2` | ok |
| 761 | `GET` | `/v1/tellers/{tellerId}` | Teller Cash Management | Retrieve tellers | 09 | `T2` | ok |
| 762 | `PUT` | `/v1/tellers/{tellerId}` | Teller Cash Management | Update teller | 09 | `T2` | ok |
| 763 | `GET` | `/v1/tellers/{tellerId}/cashiers` | Teller Cash Management | List Cashiers | 09 | `T2` | ok |
| 764 | `POST` | `/v1/tellers/{tellerId}/cashiers` | Teller Cash Management | Create Cashiers | 09 | `T1` | ok |
| 765 | `GET` | `/v1/tellers/{tellerId}/cashiers/template` | Teller Cash Management | Find Cashiers | 09 | `T2-template` | ok |
| 766 | `DELETE` | `/v1/tellers/{tellerId}/cashiers/{cashierId}` | Teller Cash Management | Delete Cashier | 09 | `T2` | ok |
| 767 | `GET` | `/v1/tellers/{tellerId}/cashiers/{cashierId}` | Teller Cash Management | Retrieve a cashier | 09 | `T2` | ok |
| 768 | `PUT` | `/v1/tellers/{tellerId}/cashiers/{cashierId}` | Teller Cash Management | Update Cashier | 09 | `T2` | ok |
| 769 | `POST` | `/v1/tellers/{tellerId}/cashiers/{cashierId}/allocate` | Teller Cash Management | Allocate Cash To Cashier | 09 | `T1` | ok |
| 770 | `POST` | `/v1/tellers/{tellerId}/cashiers/{cashierId}/settle` | Teller Cash Management | Settle Cash From Cashier | 09 | `T2` | ok |
| 771 | `GET` | `/v1/tellers/{tellerId}/cashiers/{cashierId}/summaryandtransactions` | Teller Cash Management | Retrieve Transactions With Summary For Cashier | 09 | `T2` | ok |
| 772 | `GET` | `/v1/tellers/{tellerId}/cashiers/{cashierId}/transactions` | Teller Cash Management | Retrieve Cashier Transactions | 09 | `T2` | ok |
| 773 | `GET` | `/v1/tellers/{tellerId}/cashiers/{cashierId}/transactions/template` | Teller Cash Management | Retrieve Cashier Transaction Template | 09 | `T2-template` | ok |
| 774 | `GET` | `/v1/templates` | templates | Retrieve all UGDs | 09 | `T2` | ok |
| 775 | `POST` | `/v1/templates` | templates | Add a UGD | 09 | `T2` | ok |
| 776 | `GET` | `/v1/templates/template` | templates | Retrieve UGD Details Template | 09 | `T2-template` | ok |
| 777 | `DELETE` | `/v1/templates/{templateId}` | templates | Delete a UGD | 09 | `T2` | ok |
| 778 | `GET` | `/v1/templates/{templateId}` | templates | Retrieve a UGD | 09 | `T2` | ok |
| 779 | `POST` | `/v1/templates/{templateId}` | templates | — | 09 | `T2` | ok |
| 780 | `PUT` | `/v1/templates/{templateId}` | templates | Update a UGD | 09 | `T2` | ok |
| 781 | `GET` | `/v1/templates/{templateId}/template` | templates | — | 09 | `T2-template` | ok |
| 782 | `GET` | `/v1/twofactor/configure` | — | — | 09 | `T2` | ok |
| 783 | `PUT` | `/v1/twofactor/configure` | — | — | 09 | `T2` | ok |
| 784 | `DELETE` | `/v1/{entityType}/{entityId}/images` | — | — | 09 | `T2` | ok |
| 785 | `GET` | `/v1/{entityType}/{entityId}/images` | — | — | 09 | `T2` | ok |
| 786 | `POST` | `/v1/{entityType}/{entityId}/images` | — | — | 09 | `T2` | ok |
| 787 | `PUT` | `/v1/{entityType}/{entityId}/images` | — | — | 09 | `T2` | ok |
| 788 | `GET` | `/v2/audits` | AuditsV2 | List Audits | 09 | `T2` | ok |
| 789 | `GET` | `/v1/CreditBureauConfiguration` | Credit Bureau Configuration | — | 10 | `T2` | ok |
| 790 | `GET` | `/v1/CreditBureauConfiguration/config/{organisationCreditBureauId}` | Credit Bureau Configuration | — | 10 | `T2` | ok |
| 791 | `PUT` | `/v1/CreditBureauConfiguration/configuration/{configurationId}` | Credit Bureau Configuration | — | 10 | `T2` | ok |
| 792 | `POST` | `/v1/CreditBureauConfiguration/configuration/{creditBureauId}` | Credit Bureau Configuration | — | 10 | `T2` | ok |
| 793 | `GET` | `/v1/CreditBureauConfiguration/loanProduct` | Credit Bureau Configuration | — | 10 | `T2` | ok |
| 794 | `GET` | `/v1/CreditBureauConfiguration/loanProduct/{loanProductId}` | Credit Bureau Configuration | — | 10 | `T2` | ok |
| 795 | `GET` | `/v1/CreditBureauConfiguration/mappings` | Credit Bureau Configuration | — | 10 | `T2` | ok |
| 796 | `PUT` | `/v1/CreditBureauConfiguration/mappings` | Credit Bureau Configuration | — | 10 | `T2` | ok |
| 797 | `POST` | `/v1/CreditBureauConfiguration/mappings/{organisationCreditBureauId}` | Credit Bureau Configuration | — | 10 | `T2` | ok |
| 798 | `GET` | `/v1/CreditBureauConfiguration/organisationCreditBureau` | Credit Bureau Configuration | — | 10 | `T2` | ok |
| 799 | `PUT` | `/v1/CreditBureauConfiguration/organisationCreditBureau` | Credit Bureau Configuration | — | 10 | `T2` | ok |
| 800 | `POST` | `/v1/CreditBureauConfiguration/organisationCreditBureau/{organisationCreditBureauId}` | Credit Bureau Configuration | — | 10 | `T2` | ok |
| 801 | `POST` | `/v1/creditBureauIntegration/addCreditReport` | Credit Bureau Integration | — | 10 | `T2` | cần cấu hình |
| 802 | `POST` | `/v1/creditBureauIntegration/creditReport` | Credit Bureau Integration | — | 10 | `T2` | cần cấu hình |
| 803 | `GET` | `/v1/creditBureauIntegration/creditReport/{creditBureauId}` | Credit Bureau Integration | — | 10 | `T2` | cần cấu hình |
| 804 | `DELETE` | `/v1/creditBureauIntegration/deleteCreditReport/{creditBureauId}` | Credit Bureau Integration | — | 10 | `T2` | cần cấu hình |
| 805 | `POST` | `/v1/creditBureauIntegration/saveCreditReport` | Credit Bureau Integration | — | 10 | `T2` | cần cấu hình |
| 806 | `GET` | `/v1/delinquency/buckets` | Delinquency Range and Buckets Management | List all Delinquency Buckets | 10 | `T2` | ok |
| 807 | `POST` | `/v1/delinquency/buckets` | Delinquency Range and Buckets Management | Create Delinquency Bucket | 10 | `T2` | ok |
| 808 | `GET` | `/v1/delinquency/buckets/template` | Delinquency Range and Buckets Management | Template for Delinquency Buckets | 10 | `T2-template` | ok |
| 809 | `DELETE` | `/v1/delinquency/buckets/{delinquencyBucketId}` | Delinquency Range and Buckets Management | Delete Delinquency Bucket based on the Id | 10 | `T2` | ok |
| 810 | `GET` | `/v1/delinquency/buckets/{delinquencyBucketId}` | Delinquency Range and Buckets Management | Retrieve a specific Delinquency Bucket based on the Id | 10 | `T2` | ok |
| 811 | `PUT` | `/v1/delinquency/buckets/{delinquencyBucketId}` | Delinquency Range and Buckets Management | Update Delinquency Bucket based on the Id | 10 | `T2` | ok |
| 812 | `GET` | `/v1/delinquency/ranges` | Delinquency Range and Buckets Management | List all Delinquency Ranges | 10 | `T2` | ok |
| 813 | `POST` | `/v1/delinquency/ranges` | Delinquency Range and Buckets Management | Create Delinquency Range | 10 | `T2` | ok |
| 814 | `DELETE` | `/v1/delinquency/ranges/{delinquencyRangeId}` | Delinquency Range and Buckets Management | Update Delinquency Range based on the Id | 10 | `T2` | ok |
| 815 | `GET` | `/v1/delinquency/ranges/{delinquencyRangeId}` | Delinquency Range and Buckets Management | Retrieve a specific Delinquency Range based on the Id | 10 | `T2` | ok |
| 816 | `PUT` | `/v1/delinquency/ranges/{delinquencyRangeId}` | Delinquency Range and Buckets Management | Update Delinquency Range based on the Id | 10 | `T2` | ok |
| 817 | `GET` | `/v1/external-asset-owners` | External Asset Owners | Get all External Asset Owner with details | 10 | `T2` | ok |
| 818 | `POST` | `/v1/external-asset-owners` | External Asset Owners | Create an External Asset Owner using the External Id | 10 | `T2` | ok |
| 819 | `GET` | `/v1/external-asset-owners/loan-product/template` | External Asset Owner Loan Product Attributes | Retrieve External Asset Owner Loan Product Attributes Template | 10 | `T2-template` | ok |
| 820 | `GET` | `/v1/external-asset-owners/loan-product/{loanProductId}/attributes` | External Asset Owner Loan Product Attributes | Retrieve All Loan Product Attributes | 10 | `T2` | ok |
| 821 | `POST` | `/v1/external-asset-owners/loan-product/{loanProductId}/attributes` | External Asset Owner Loan Product Attributes | Create External Asset Owner Loan Product Attribute | 10 | `T2` | ok |
| 822 | `DELETE` | `/v1/external-asset-owners/loan-product/{loanProductId}/attributes/{id}` | External Asset Owner Loan Product Attributes | Delete a Loan Product Attribute | 10 | `T2` | ok |
| 823 | `PUT` | `/v1/external-asset-owners/loan-product/{loanProductId}/attributes/{id}` | External Asset Owner Loan Product Attributes | Update a Loan Product Attribute | 10 | `T2` | ok |
| 824 | `GET` | `/v1/external-asset-owners/loans/external-id/{loanExternalId}/attributes` | External Asset Owners | Retrieve the loan-level external asset owner attributes of a loan by loan external id | 10 | `T3-mirror` | ok |
| 825 | `GET` | `/v1/external-asset-owners/loans/{loanId}/attributes` | External Asset Owners | Retrieve the loan-level external asset owner attributes of a loan | 10 | `T2` | ok |
| 826 | `PUT` | `/v1/external-asset-owners/loans/{loanId}/attributes` | External Asset Owners | Correct a loan-level external asset owner attribute | 10 | `T2` | ok |
| 827 | `GET` | `/v1/external-asset-owners/owners/external-id/{ownerExternalId}/journal-entries` | External Asset Owners | Retrieve Journal Entries of Owner | 10 | `T3-mirror` | ok |
| 828 | `POST` | `/v1/external-asset-owners/search` | External Asset Owners | Search External Asset Owner Transfers by text or date ranges to settlement or effective dates | 10 | `T2` | ok |
| 829 | `GET` | `/v1/external-asset-owners/transfers` | External Asset Owners | Retrieve External Asset Owner Transfers | 10 | `T2` | ok |
| 830 | `GET` | `/v1/external-asset-owners/transfers/active-transfer` | External Asset Owners | Retrieve Active Asset Owner Transfer | 10 | `T2` | ok |
| 831 | `POST` | `/v1/external-asset-owners/transfers/external-id/{externalId}` | External Asset Owners | Transfer external asset by external ID | 10 | `T3-mirror` | ok |
| 832 | `POST` | `/v1/external-asset-owners/transfers/loans/external-id/{loanExternalId}` | External Asset Owners | — | 10 | `T3-mirror` | ok |
| 833 | `POST` | `/v1/external-asset-owners/transfers/loans/{loanId}` | External Asset Owners | — | 10 | `T2` | ok |
| 834 | `POST` | `/v1/external-asset-owners/transfers/{id}` | External Asset Owners | Transfer external asset | 10 | `T2` | ok |
| 835 | `GET` | `/v1/external-asset-owners/transfers/{transferId}/journal-entries` | External Asset Owners | Retrieve Journal Entries of Transfer | 10 | `T2` | ok |
| 836 | `DELETE` | `/v1/internal/working-capital-loans/internal/lastCobRun` | Working Capital Loan Internal COB Api | — | 10 | `T3-internal` | cần cấu hình |
| 837 | `POST` | `/v1/internal/working-capital-loans/internal/lastCobRun` | Working Capital Loan Internal COB Api | — | 10 | `T3-internal` | cần cấu hình |
| 838 | `POST` | `/v1/internal/working-capital-loans/{loanId}/activate` | Working Capital Loans | Activate a Working Capital Loan (testing only) | 10 | `T3-internal` | ok |
| 839 | `POST` | `/v1/internal/working-capital-loans/{loanId}/amortization-schedule` | Working Capital Loans | Generate and save Projected Amortization Schedule (testing) | 10 | `T3-internal` | ok |
| 840 | `POST` | `/v1/internal/working-capital-loans/{loanId}/generate-next-delinquency-period` | Working Capital Loans | Generate next delinquency range schedule period (testing only) | 10 | `T3-internal` | ok |
| 841 | `POST` | `/v1/internal/working-capital-loans/{loanId}/place-lock/{lockOwner}` | Working Capital Loan Account Lock | — | 10 | `T3-internal` | ok |
| 842 | `GET` | `/v1/interoperation/accounts/{accountId}` | Inter Operation | Query Interoperation Account details | 10 | `T2` | cần cấu hình |
| 843 | `GET` | `/v1/interoperation/accounts/{accountId}/identifiers` | Inter Operation | Query Interoperation secondary identifiers by Account Id | 10 | `T2` | cần cấu hình |
| 844 | `GET` | `/v1/interoperation/accounts/{accountId}/kyc` | Inter Operation | Query KYC by Account Id | 10 | `T2` | cần cấu hình |
| 845 | `GET` | `/v1/interoperation/accounts/{accountId}/transactions` | Inter Operation | Query transactions by Account Id | 10 | `T2` | cần cấu hình |
| 846 | `GET` | `/v1/interoperation/health` | Inter Operation | Query Interoperation Health Request | 10 | `T2` | cần cấu hình |
| 847 | `DELETE` | `/v1/interoperation/parties/{idType}/{idValue}` | Inter Operation | Allow Interoperation Identifier registration | 10 | `T2` | cần cấu hình |
| 848 | `GET` | `/v1/interoperation/parties/{idType}/{idValue}` | Inter Operation | Query Interoperation Account by secondary identifier | 10 | `T2` | cần cấu hình |
| 849 | `POST` | `/v1/interoperation/parties/{idType}/{idValue}` | Inter Operation | Interoperation Identifier registration | 10 | `T2` | cần cấu hình |
| 850 | `DELETE` | `/v1/interoperation/parties/{idType}/{idValue}/{subIdOrType}` | Inter Operation | Allow Interoperation Identifier registration | 10 | `T2` | cần cấu hình |
| 851 | `GET` | `/v1/interoperation/parties/{idType}/{idValue}/{subIdOrType}` | Inter Operation | Query Interoperation Account by secondary identifier | 10 | `T2` | cần cấu hình |
| 852 | `POST` | `/v1/interoperation/parties/{idType}/{idValue}/{subIdOrType}` | Inter Operation | Interoperation Identifier registration | 10 | `T2` | cần cấu hình |
| 853 | `POST` | `/v1/interoperation/quotes` | Inter Operation | Calculate Interoperation Quote | 10 | `T2` | cần cấu hình |
| 854 | `POST` | `/v1/interoperation/requests` | Inter Operation | Allow Interoperation Transaction Request | 10 | `T2` | cần cấu hình |
| 855 | `POST` | `/v1/interoperation/transactions/{accountId}/disburse` | Inter Operation | Disburse Loan by Account Id | 10 | `T2` | cần cấu hình |
| 856 | `POST` | `/v1/interoperation/transactions/{accountId}/loanrepayment` | Inter Operation | Loan Repayment by Account Id | 10 | `T2` | cần cấu hình |
| 857 | `GET` | `/v1/interoperation/transactions/{transactionCode}/quotes/{quoteCode}` | Inter Operation | Query Interoperation Quote | 10 | `T2` | cần cấu hình |
| 858 | `GET` | `/v1/interoperation/transactions/{transactionCode}/requests/{requestCode}` | Inter Operation | Query Interoperation Transaction Request | 10 | `T2` | cần cấu hình |
| 859 | `GET` | `/v1/interoperation/transactions/{transactionCode}/transfers/{transferCode}` | Inter Operation | Query Interoperation Transfer | 10 | `T2` | cần cấu hình |
| 860 | `POST` | `/v1/interoperation/transfers` | Inter Operation | Prepare Interoperation Transfer | 10 | `T2` | cần cấu hình |
| 861 | `GET` | `/v1/likelihood/{ppiName}` | Likelihood | — | 10 | `T2` | ok |
| 862 | `GET` | `/v1/likelihood/{ppiName}/{likelihoodId}` | Likelihood | — | 10 | `T2` | ok |
| 863 | `PUT` | `/v1/likelihood/{ppiName}/{likelihoodId}` | Likelihood | — | 10 | `T2` | ok |
| 864 | `GET` | `/v1/povertyLine/{ppiName}` | Poverty Line | — | 10 | `T2` | ok |
| 865 | `GET` | `/v1/povertyLine/{ppiName}/{likelihoodId}` | Poverty Line | — | 10 | `T2` | ok |
| 866 | `GET` | `/v1/surveys/scorecards/clients/{clientId}` | Score Card | — | 10 | `T2` | ok |
| 867 | `GET` | `/v1/surveys/scorecards/{surveyId}` | Score Card | List all Scorecard entries | 10 | `T2` | ok |
| 868 | `POST` | `/v1/surveys/scorecards/{surveyId}` | Score Card | Create a Scorecard entry | 10 | `T2` | ok |
| 869 | `GET` | `/v1/surveys/scorecards/{surveyId}/clients/{clientId}` | Score Card | — | 10 | `T2` | ok |
| 870 | `DELETE` | `/v1/tenants/{tenantId}/oidc-config` | Tenant OIDC Configuration | Delete OIDC configuration for a tenant | 10 | `T2` | cần cấu hình |
| 871 | `GET` | `/v1/tenants/{tenantId}/oidc-config` | Tenant OIDC Configuration | Retrieve OIDC configuration for a tenant | 10 | `T2` | cần cấu hình |
| 872 | `POST` | `/v1/tenants/{tenantId}/oidc-config` | Tenant OIDC Configuration | Create OIDC configuration for a tenant | 10 | `T2` | cần cấu hình |
| 873 | `PUT` | `/v1/tenants/{tenantId}/oidc-config` | Tenant OIDC Configuration | Update OIDC configuration for a tenant | 10 | `T2` | cần cấu hình |
| 874 | `GET` | `/v1/working-capital-loan-products` | Working Capital Loan Products | List Working Capital Loan Products | 10 | `T2` | ok |
| 875 | `POST` | `/v1/working-capital-loan-products` | Working Capital Loan Products | Create a Working Capital Loan Product | 10 | `T2` | ok |
| 876 | `DELETE` | `/v1/working-capital-loan-products/external-id/{externalProductId}` | Working Capital Loan Products | Delete a Working Capital Loan Product | 10 | `T3-mirror` | ok |
| 877 | `GET` | `/v1/working-capital-loan-products/external-id/{externalProductId}` | Working Capital Loan Products | Retrieve a Working Capital Loan Product | 10 | `T3-mirror` | ok |
| 878 | `PUT` | `/v1/working-capital-loan-products/external-id/{externalProductId}` | Working Capital Loan Products | Update a Working Capital Loan Product | 10 | `T3-mirror` | ok |
| 879 | `GET` | `/v1/working-capital-loan-products/template` | Working Capital Loan Products | Retrieve Working Capital Loan Product Details Template | 10 | `T2-template` | ok |
| 880 | `DELETE` | `/v1/working-capital-loan-products/{productId}` | Working Capital Loan Products | Delete a Working Capital Loan Product | 10 | `T2` | ok |
| 881 | `GET` | `/v1/working-capital-loan-products/{productId}` | Working Capital Loan Products | Retrieve a Working Capital Loan Product | 10 | `T2` | ok |
| 882 | `PUT` | `/v1/working-capital-loan-products/{productId}` | Working Capital Loan Products | Update a Working Capital Loan Product | 10 | `T2` | ok |
| 883 | `GET` | `/v1/working-capital-loans` | Working Capital Loans | List Working Capital Loans | 10 | `T2` | ok |
| 884 | `POST` | `/v1/working-capital-loans` | Working Capital Loans | Submit a Working Capital Loan application | 10 | `T2` | ok |
| 885 | `POST` | `/v1/working-capital-loans/catch-up` | Working Capital Loan COB Catch Up | Executes Working Capital Loan COB Catch Up | 10 | `T2` | ok |
| 886 | `GET` | `/v1/working-capital-loans/external-id/{externalId}/delinquencyrangetags` | Working Capital Loans | Retrieve the Loan Delinquency Tag history using the Loan External Id | 10 | `T3-mirror` | ok |
| 887 | `DELETE` | `/v1/working-capital-loans/external-id/{loanExternalId}` | Working Capital Loans | Delete a Working Capital Loan application by external id | 10 | `T3-mirror` | ok |
| 888 | `GET` | `/v1/working-capital-loans/external-id/{loanExternalId}` | Working Capital Loans | Retrieve a Working Capital Loan by external id | 10 | `T3-mirror` | ok |
| 889 | `POST` | `/v1/working-capital-loans/external-id/{loanExternalId}` | Working Capital Loans | Approve/Reject/Undo-approve/Disburse/Undo-disburse a Working Capital Loan by external id | 10 | `T3-mirror` | ok |
| 890 | `PUT` | `/v1/working-capital-loans/external-id/{loanExternalId}` | Working Capital Loans | Modify a Working Capital Loan application by external id | 10 | `T3-mirror` | ok |
| 891 | `GET` | `/v1/working-capital-loans/external-id/{loanExternalId}/breach-actions` | Working Capital Loan Breach Actions | Retrieve Breach Actions by external id | 10 | `T3-mirror` | ok |
| 892 | `POST` | `/v1/working-capital-loans/external-id/{loanExternalId}/breach-actions` | Working Capital Loan Breach Actions | Create Breach Action by external id | 10 | `T3-mirror` | ok |
| 893 | `GET` | `/v1/working-capital-loans/external-id/{loanExternalId}/charges` | Working Capital Loan Charges | List Loan Charges | 10 | `T3-mirror` | ok |
| 894 | `POST` | `/v1/working-capital-loans/external-id/{loanExternalId}/charges` | Working Capital Loan Charges | Create a Loan Charge (no command provided) | 10 | `T3-mirror` | ok |
| 895 | `GET` | `/v1/working-capital-loans/external-id/{loanExternalId}/charges/external-id/{loanChargeExternalId}` | Working Capital Loan Charges | Retrieve a Loan Charge | 10 | `T3-mirror` | ok |
| 896 | `POST` | `/v1/working-capital-loans/external-id/{loanExternalId}/charges/external-id/{loanChargeExternalId}` | Working Capital Loan Charges | Adjust or Waive a Working Capital Loan Charge by Loan and Charge External Ids | 10 | `T3-mirror` | ok |
| 897 | `GET` | `/v1/working-capital-loans/external-id/{loanExternalId}/charges/template` | Working Capital Loan Charges | Retrieve Working Capital Loan Charges Template | 10 | `T3-mirror` | ok |
| 898 | `GET` | `/v1/working-capital-loans/external-id/{loanExternalId}/charges/{loanChargeId}` | Working Capital Loan Charges | Retrieve a Loan Charge | 10 | `T3-mirror` | ok |
| 899 | `POST` | `/v1/working-capital-loans/external-id/{loanExternalId}/charges/{loanChargeId}` | Working Capital Loan Charges | Adjust or Waive a Working Capital Loan Charge by Loan External Id | 10 | `T3-mirror` | ok |
| 900 | `GET` | `/v1/working-capital-loans/external-id/{loanExternalId}/delinquency-actions` | Working Capital Loan Delinquency Actions | Retrieve Delinquency Actions by external id | 10 | `T3-mirror` | ok |
| 901 | `POST` | `/v1/working-capital-loans/external-id/{loanExternalId}/delinquency-actions` | Working Capital Loan Delinquency Actions | Create Delinquency Action by external id | 10 | `T3-mirror` | ok |
| 902 | `PUT` | `/v1/working-capital-loans/external-id/{loanExternalId}/discount` | Working Capital Loans | Update discount for a disbursed Working Capital Loan by external id | 10 | `T3-mirror` | ok |
| 903 | `PUT` | `/v1/working-capital-loans/external-id/{loanExternalId}/mark-as-fraud` | Working Capital Loans | Mark or unmark a Working Capital Loan as fraudulent by external id | 10 | `T3-mirror` | ok |
| 904 | `GET` | `/v1/working-capital-loans/external-id/{loanExternalId}/near-breach-actions` | Working Capital Loan Near Breach Actions | Retrieve near breach actions for a Working Capital Loan by external id | 10 | `T3-mirror` | ok |
| 905 | `POST` | `/v1/working-capital-loans/external-id/{loanExternalId}/near-breach-actions` | Working Capital Loan Near Breach Actions | Create a near breach action for an active Working Capital Loan by external id | 10 | `T3-mirror` | ok |
| 906 | `GET` | `/v1/working-capital-loans/external-id/{loanExternalId}/originators` | Working Capital Loan Originators | Retrieve originators for a working capital loan by loan external ID | 10 | `T3-mirror` | ok |
| 907 | `DELETE` | `/v1/working-capital-loans/external-id/{loanExternalId}/originators/external-id/{originatorExternalId}` | Working Capital Loan Originators | Detach originator from working capital loan by loan external ID and originator external ID | 10 | `T3-mirror` | ok |
| 908 | `POST` | `/v1/working-capital-loans/external-id/{loanExternalId}/originators/external-id/{originatorExternalId}` | Working Capital Loan Originators | Attach originator to working capital loan by loan external ID and originator external ID | 10 | `T3-mirror` | ok |
| 909 | `DELETE` | `/v1/working-capital-loans/external-id/{loanExternalId}/originators/{originatorId}` | Working Capital Loan Originators | Detach originator from working capital loan by loan external ID and originator ID | 10 | `T3-mirror` | ok |
| 910 | `POST` | `/v1/working-capital-loans/external-id/{loanExternalId}/originators/{originatorId}` | Working Capital Loan Originators | Attach originator to working capital loan by loan external ID and originator ID | 10 | `T3-mirror` | ok |
| 911 | `PUT` | `/v1/working-capital-loans/external-id/{loanExternalId}/payment-rate` | Working Capital Loans | Update period payment rate for an active Working Capital Loan by external id | 10 | `T3-mirror` | ok |
| 912 | `GET` | `/v1/working-capital-loans/external-id/{loanExternalId}/rate-changes` | Working Capital Loans | Retrieve rate change history for a Working Capital Loan by external id | 10 | `T3-mirror` | ok |
| 913 | `GET` | `/v1/working-capital-loans/external-id/{loanExternalId}/transactions` | Working Capital Loan Transactions | Retrieve transactions by loan external id | 10 | `T3-mirror` | ok |
| 914 | `POST` | `/v1/working-capital-loans/external-id/{loanExternalId}/transactions` | Working Capital Loan Transactions | Execute Working Capital Loan transaction by external id | 10 | `T3-mirror` | ok |
| 915 | `GET` | `/v1/working-capital-loans/external-id/{loanExternalId}/transactions/external-id/{externalTransactionId}` | Working Capital Loan Transactions | Retrieve a transaction by loan and transaction external ids | 10 | `T3-mirror` | ok |
| 916 | `POST` | `/v1/working-capital-loans/external-id/{loanExternalId}/transactions/external-id/{transactionExternalId}` | Working Capital Loan Transactions | Execute Working Capital Loan transaction command by loan external id and transaction external id | 10 | `T3-mirror` | ok |
| 917 | `GET` | `/v1/working-capital-loans/external-id/{loanExternalId}/transactions/template` | Working Capital Loan Transactions | Get Working Capital Loan transaction template by loan external id | 10 | `T3-mirror` | ok |
| 918 | `GET` | `/v1/working-capital-loans/external-id/{loanExternalId}/transactions/{transactionId}` | Working Capital Loan Transactions | Retrieve a transaction by loan external id and transaction id | 10 | `T3-mirror` | ok |
| 919 | `POST` | `/v1/working-capital-loans/external-id/{loanExternalId}/transactions/{transactionId}` | Working Capital Loan Transactions | Execute Working Capital Loan transaction command by loan external id and transaction id | 10 | `T3-mirror` | ok |
| 920 | `GET` | `/v1/working-capital-loans/is-catch-up-running` | Working Capital Loan COB Catch Up | Retrieves whether Working Capital Loan COB catch up is running | 10 | `T2` | ok |
| 921 | `GET` | `/v1/working-capital-loans/oldest-cob-closed` | Working Capital Loan COB Catch Up | Retrieves the oldest COB processed Working Capital Loan | 10 | `T2` | ok |
| 922 | `GET` | `/v1/working-capital-loans/template` | Working Capital Loans | Retrieve Working Capital Loan application template | 10 | `T2-template` | ok |
| 923 | `DELETE` | `/v1/working-capital-loans/{loanId}` | Working Capital Loans | Delete a Working Capital Loan application | 10 | `T2` | ok |
| 924 | `GET` | `/v1/working-capital-loans/{loanId}` | Working Capital Loans | Retrieve a Working Capital Loan | 10 | `T2` | ok |
| 925 | `POST` | `/v1/working-capital-loans/{loanId}` | Working Capital Loans | Approve/Reject/Undo-approve/Disburse/Undo-disburse a Working Capital Loan | 10 | `T2` | ok |
| 926 | `PUT` | `/v1/working-capital-loans/{loanId}` | Working Capital Loans | Modify a Working Capital Loan application | 10 | `T2` | ok |
| 927 | `GET` | `/v1/working-capital-loans/{loanId}/amortization-schedule` | Working Capital Loans | Retrieve Projected Amortization Schedule | 10 | `T2` | ok |
| 928 | `GET` | `/v1/working-capital-loans/{loanId}/breach-actions` | Working Capital Loan Breach Actions | Retrieve Breach Actions | 10 | `T2` | ok |
| 929 | `POST` | `/v1/working-capital-loans/{loanId}/breach-actions` | Working Capital Loan Breach Actions | Create Breach Action | 10 | `T2` | ok |
| 930 | `GET` | `/v1/working-capital-loans/{loanId}/breach-schedule` | Working Capital Loan Breach Schedule | Retrieve Breach Schedule | 10 | `T2` | ok |
| 931 | `GET` | `/v1/working-capital-loans/{loanId}/charges` | Working Capital Loan Charges | List Loan Charges | 10 | `T2` | ok |
| 932 | `POST` | `/v1/working-capital-loans/{loanId}/charges` | Working Capital Loan Charges | Create a Loan Charge  | 10 | `T2` | ok |
| 933 | `GET` | `/v1/working-capital-loans/{loanId}/charges/external-id/{loanChargeExternalId}` | Working Capital Loan Charges | Retrieve a Loan Charge | 10 | `T3-mirror` | ok |
| 934 | `POST` | `/v1/working-capital-loans/{loanId}/charges/external-id/{loanChargeExternalId}` | Working Capital Loan Charges | Adjust or Waive a Working Capital Loan Charge by Charge External Id | 10 | `T3-mirror` | ok |
| 935 | `GET` | `/v1/working-capital-loans/{loanId}/charges/template` | Working Capital Loan Charges | Retrieve Working Capital Loan Charges Template | 10 | `T2-template` | ok |
| 936 | `GET` | `/v1/working-capital-loans/{loanId}/charges/{loanChargeId}` | Working Capital Loan Charges | Retrieve a Loan Charge | 10 | `T2` | ok |
| 937 | `POST` | `/v1/working-capital-loans/{loanId}/charges/{loanChargeId}` | Working Capital Loan Charges | Adjust or Waive a Working Capital Loan Charge | 10 | `T2` | ok |
| 938 | `GET` | `/v1/working-capital-loans/{loanId}/delinquency-actions` | Working Capital Loan Delinquency Actions | Retrieve Delinquency Actions | 10 | `T2` | ok |
| 939 | `POST` | `/v1/working-capital-loans/{loanId}/delinquency-actions` | Working Capital Loan Delinquency Actions | Create Delinquency Action | 10 | `T2` | ok |
| 940 | `GET` | `/v1/working-capital-loans/{loanId}/delinquency-range-schedule` | Working Capital Loan Delinquency Range Schedule | Retrieve Delinquency Range Schedule | 10 | `T2` | ok |
| 941 | `GET` | `/v1/working-capital-loans/{loanId}/delinquencyrangetags` | Working Capital Loans | Retrieve the Loan Delinquency Tag history using the Loan Id | 10 | `T2` | ok |
| 942 | `PUT` | `/v1/working-capital-loans/{loanId}/discount` | Working Capital Loans | Update discount for a disbursed Working Capital Loan | 10 | `T2` | ok |
| 943 | `PUT` | `/v1/working-capital-loans/{loanId}/mark-as-fraud` | Working Capital Loans | Mark or unmark a Working Capital Loan as fraudulent | 10 | `T2` | ok |
| 944 | `GET` | `/v1/working-capital-loans/{loanId}/near-breach-actions` | Working Capital Loan Near Breach Actions | Retrieve near breach actions for a Working Capital Loan | 10 | `T2` | ok |
| 945 | `POST` | `/v1/working-capital-loans/{loanId}/near-breach-actions` | Working Capital Loan Near Breach Actions | Create a near breach action for an active Working Capital Loan | 10 | `T2` | ok |
| 946 | `GET` | `/v1/working-capital-loans/{loanId}/originators` | Working Capital Loan Originators | Retrieve originators for a working capital loan by loan ID | 10 | `T2` | ok |
| 947 | `DELETE` | `/v1/working-capital-loans/{loanId}/originators/external-id/{originatorExternalId}` | Working Capital Loan Originators | Detach originator from working capital loan by loan ID and originator external ID | 10 | `T3-mirror` | ok |
| 948 | `POST` | `/v1/working-capital-loans/{loanId}/originators/external-id/{originatorExternalId}` | Working Capital Loan Originators | Attach originator to working capital loan by loan ID and originator external ID | 10 | `T3-mirror` | ok |
| 949 | `DELETE` | `/v1/working-capital-loans/{loanId}/originators/{originatorId}` | Working Capital Loan Originators | Detach originator from working capital loan by IDs | 10 | `T2` | ok |
| 950 | `POST` | `/v1/working-capital-loans/{loanId}/originators/{originatorId}` | Working Capital Loan Originators | Attach originator to working capital loan by IDs | 10 | `T2` | ok |
| 951 | `PUT` | `/v1/working-capital-loans/{loanId}/payment-rate` | Working Capital Loans | Update period payment rate for an active Working Capital Loan | 10 | `T2` | ok |
| 952 | `GET` | `/v1/working-capital-loans/{loanId}/rate-changes` | Working Capital Loans | Retrieve rate change history for a Working Capital Loan | 10 | `T2` | ok |
| 953 | `GET` | `/v1/working-capital-loans/{loanId}/template` | Working Capital Loan Transactions | Retrieve Working Capital Loan action template | 10 | `T2-template` | ok |
| 954 | `GET` | `/v1/working-capital-loans/{loanId}/transactions` | Working Capital Loan Transactions | Retrieve transactions | 10 | `T2` | ok |
| 955 | `POST` | `/v1/working-capital-loans/{loanId}/transactions` | Working Capital Loan Transactions | Execute Working Capital Loan transaction | 10 | `T2` | ok |
| 956 | `GET` | `/v1/working-capital-loans/{loanId}/transactions/external-id/{externalTransactionId}` | Working Capital Loan Transactions | Retrieve a transaction by external id | 10 | `T3-mirror` | ok |
| 957 | `POST` | `/v1/working-capital-loans/{loanId}/transactions/external-id/{transactionExternalId}` | Working Capital Loan Transactions | Execute Working Capital Loan transaction command by loan id and transaction external id | 10 | `T3-mirror` | ok |
| 958 | `GET` | `/v1/working-capital-loans/{loanId}/transactions/template` | Working Capital Loan Transactions | Get Working Capital Loan transaction template by loan id | 10 | `T2-template` | ok |
| 959 | `GET` | `/v1/working-capital-loans/{loanId}/transactions/{transactionId}` | Working Capital Loan Transactions | Retrieve a transaction | 10 | `T2` | ok |
| 960 | `POST` | `/v1/working-capital-loans/{loanId}/transactions/{transactionId}` | Working Capital Loan Transactions | Execute Working Capital Loan transaction command by loan id and transaction id | 10 | `T2` | ok |
| 961 | `GET` | `/v1/working-capital/breach/breaches` | Working Capital Breach | List Working Capital Breaches | 10 | `T2` | ok |
| 962 | `POST` | `/v1/working-capital/breach/breaches` | Working Capital Breach | Create Working Capital Breach | 10 | `T2` | ok |
| 963 | `DELETE` | `/v1/working-capital/breach/breaches/{breachId}` | Working Capital Breach | Delete Working Capital Breach | 10 | `T2` | ok |
| 964 | `GET` | `/v1/working-capital/breach/breaches/{breachId}` | Working Capital Breach | Retrieve Working Capital Breach | 10 | `T2` | ok |
| 965 | `PUT` | `/v1/working-capital/breach/breaches/{breachId}` | Working Capital Breach | Update Working Capital Breach | 10 | `T2` | ok |
| 966 | `GET` | `/v1/working-capital/breach/template` | Working Capital Breach | Retrieve Working Capital Breach template | 10 | `T2-template` | ok |
| 967 | `GET` | `/v1/working-capital/near-breach` | Working Capital Near Breach | List Working Capital Near Breaches | 10 | `T2` | ok |
| 968 | `POST` | `/v1/working-capital/near-breach` | Working Capital Near Breach | Create Working Capital Near Breach | 10 | `T2` | ok |
| 969 | `DELETE` | `/v1/working-capital/near-breach/{breachId}` | Working Capital Near Breach | Delete Working Capital Near Breach | 10 | `T2` | ok |
| 970 | `GET` | `/v1/working-capital/near-breach/{breachId}` | Working Capital Near Breach | Retrieve Working Capital Near Breach | 10 | `T2` | ok |
| 971 | `PUT` | `/v1/working-capital/near-breach/{breachId}` | Working Capital Near Breach | Update Working Capital Near Breach | 10 | `T2` | ok |
