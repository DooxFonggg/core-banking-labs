# Phụ lục B — Bản đồ UI ↔ API

> Sinh tự động từ `web-app/src/app` bằng `tools/gen_ui_map.py`.
> Route là `#/<path>` vì web-app dùng `useHash: true`.

**380 route** trong 27 module. Cột *API* là endpoint mà component của route
gọi tới, suy ra **theo từng lời gọi method** (`this.clientService.getClientData(...)` →
`GET /clients/${clientId}`), không phải theo service — nên danh sách ngắn và đúng.

Cột *API* gộp hai nguồn: lời gọi trong component và lời gọi trong `resolver` của route
(dữ liệu router tải trước khi render). Route để trống API là màn hình tĩnh hoặc chỉ
đọc dữ liệu do route cha tải.

## account-transfers — Chuyển khoản

| Route | Component | API |
| :--- | :--- | :--- |
| `#/:standingInstructionsId/edit` | `EditStandingInstructionsComponent` | `GET /standinginstructions/${standingInstructionsId}` |
| `#/:standingInstructionsId/list-account-transactions` | `ListTransactionsComponent` | `GET /standinginstructions/${standingInstructionsId}` |
| `#/:standingInstructionsId/view` | `ViewStandingInstructionsComponent` | `GET /standinginstructions/${standingInstructionsId}` |
| `#/account-transfers/:transferid` | `ViewAccountTransferComponent` | `GET /accounttransfers/${transferId}` |
| `#/create-standing-instructions` | `CreateStandingInstructionsComponent` | `GET /standinginstructions/template`<br>`POST /standinginstructions` |
| `#/list-standing-instructions` | `ListStandingInstructionsComponent` | `DELETE /standinginstructions/${id}`<br>`GET /standinginstructions`<br>`GET /standinginstructions/template` |
| `#/make-account-transfer` | `MakeAccountTransfersComponent` | `GET /accounttransfers/template`<br>`GET /clients`<br>`POST ${environment.vNextApiUrl}${environment.vNextApiVersion}${environment.vNextApiProvider}/executetransfer`<br>`POST /accounttransfers` |

## accounting — Kế toán

| Route | Component | API |
| :--- | :--- | :--- |
| `#/accounting` | `AccountingComponent` | — |
| `#/accounting/accounting-rules` | `AccountingRulesComponent` | `GET /accountingrules` |
| `#/accounting/accounting-rules/create` | `CreateRuleComponent` | `GET /accountingrules/template`<br>`POST /accountingrules` |
| `#/accounting/accounting-rules/view/:id` | `—` | `GET /accountingrules/${accountingRuleId}` |
| `#/accounting/accounting-rules/view/:id` | `ViewRuleComponent` | `DELETE /accountingrules/${accountingRuleId}` |
| `#/accounting/accounting-rules/view/:id/edit` | `EditRuleComponent` | `GET /accountingrules/template`<br>`PUT /accountingrules/${accoutingRuleId}` |
| `#/accounting/chart-of-accounts` | `ChartOfAccountsComponent` | `GET /glaccounts` |
| `#/accounting/chart-of-accounts/gl-accounts/create` | `CreateGlAccountComponent` | `GET /glaccounts/template`<br>`POST /glaccounts` |
| `#/accounting/chart-of-accounts/gl-accounts/view/:id` | `—` | `GET /glaccounts/${glAccountId}` |
| `#/accounting/chart-of-accounts/gl-accounts/view/:id` | `ViewGlAccountComponent` | `DELETE /glaccounts/${glAccountId}` |
| `#/accounting/chart-of-accounts/gl-accounts/view/:id/edit` | `EditGlAccountComponent` | `PUT /glaccounts/${glAccountId}` |
| `#/accounting/closing-entries` | `ClosingEntriesComponent` | `GET /glclosures`<br>`GET /offices` |
| `#/accounting/closing-entries/create` | `CreateClosureComponent` | `GET /offices`<br>`POST /glclosures` |
| `#/accounting/closing-entries/view/:id` | `—` | `GET /glclosures/${accountingClosureId}` |
| `#/accounting/closing-entries/view/:id` | `ViewClosureComponent` | `DELETE /glclosures/${accountingClosureId}` |
| `#/accounting/closing-entries/view/:id/edit` | `EditClosureComponent` | — |
| `#/accounting/financial-activity-mappings` | `FinancialActivityMappingsComponent` | `GET /financialactivityaccounts` |
| `#/accounting/financial-activity-mappings/create` | `CreateFinancialActivityMappingComponent` | `GET /financialactivityaccounts/template` |
| `#/accounting/financial-activity-mappings/view/:id` | `ViewFinancialActivityMappingComponent` | `DELETE /financialactivityaccounts/${financialActivityAccountId}`<br>`GET /financialactivityaccounts/${financialActivityAccountId}` |
| `#/accounting/financial-activity-mappings/view/:id/edit` | `EditFinancialActivityMappingComponent` | `GET /financialactivityaccounts/${financialActivityAccountId}` |
| `#/accounting/journal-entries` | `SearchJournalEntryComponent` | `GET /glaccounts`<br>`GET /offices` |
| `#/accounting/journal-entries/create` | `CreateJournalEntryComponent` | `GET /currencies`<br>`GET /glaccounts`<br>`GET /offices`<br>`GET /paymenttypes`<br>`POST /journalentries` |
| `#/accounting/journal-entries/frequent-postings` | `FrequentPostingsComponent` | `GET /accountingrules`<br>`GET /currencies`<br>`GET /offices`<br>`GET /paymenttypes`<br>`POST /journalentries` |
| `#/accounting/journal-entries/transactions/view/:id` | `ViewJournalEntryTransactionComponent` | `GET /journalentries` |
| `#/accounting/migrate-opening-balances` | `MigrateOpeningBalancesComponent` | `GET /currencies`<br>`GET /offices`<br>`POST /journalentries` |
| `#/accounting/periodic-accruals` | `PeriodicAccrualsComponent` | `POST /runaccruals` |
| `#/accounting/provisioning-entries` | `ProvisioningEntriesComponent` | `GET /provisioningentries`<br>`POST /provisioningentries/${provisioningEntryId}` |
| `#/accounting/provisioning-entries/create` | `CreateProvisioningEntryComponent` | `POST /provisioningentries` |
| `#/accounting/provisioning-entries/journal-entries/view/:id` | `ViewProvisioningJournalEntriesComponent` | `GET /journalentries/provisioning` |
| `#/accounting/provisioning-entries/view/:id` | `ViewProvisioningEntryComponent` | `GET /loanproducts`<br>`GET /offices`<br>`GET /provisioningcategory`<br>`GET /provisioningentries/${provisioningEntryId}`<br>`GET /provisioningentries/entries`<br>`POST /provisioningentries/${provisioningEntryId}` |
| `#/journal-entry/view-transfer/:transferId` | `ViewJournalEntryTransactionComponent` | `GET ${this.basePath}/transfers/${transferId}/journal-entries` |
| `#/journal-entry/view/:id` | `ViewJournalEntryTransactionComponent` | `GET /journalentries` |

## app — app

| Route | Component | API |
| :--- | :--- | :--- |
| `#/**` | `NotFoundComponent` | — |

## centers — Trung tâm

| Route | Component | API |
| :--- | :--- | :--- |
| `#/centers` | `CentersComponent` | — |
| `#/centers/:centerId` | `—` | `GET /centers/${centerId}` |
| `#/centers/:centerId` | `CentersViewComponent` | `GET /datatables` |
| `#/centers/:centerId/datatables/:datatableName` | `DatatableTabComponent` | `GET /datatables/${datatableName}/${centerId}` |
| `#/centers/:centerId/edit` | `EditCenterComponent` | `GET /centers/${centerId}`<br>`PUT /groups/${centerId}` |
| `#/centers/:centerId/general` | `GeneralTabComponent` | `GET /centers/${centerId}`<br>`GET /centers/${centerId}/accounts`<br>`GET /runreports/GroupSummaryCounts` |
| `#/centers/:centerId/notes` | `NotesTabComponent` | `DELETE /groups/${centerId}/notes/${noteId}`<br>`GET /groups/${centerId}/notes`<br>`POST /groups/${centerId}/notes`<br>`PUT /groups/${centerId}/notes/${noteId}` |
| `#/centers/create` | `CreateCenterComponent` | `GET /centers/template`<br>`GET /groups`<br>`GET /offices`<br>`POST /centers` |

## clients — Khách hàng

| Route | Component | API |
| :--- | :--- | :--- |
| `#/clients` | `ClientsComponent` | — |
| `#/clients/:clientId` | `—` | `GET /clients/${clientId}` |
| `#/clients/:clientId` | `ClientsViewComponent` | `DELETE /clients/${clientId}`<br>`DELETE /clients/${clientId}/images`<br>`DELETE /clients/${parentEntityId}/documents/${documentId}`<br>`GET /clients/${clientId}`<br>`GET /clients/${clientId}/documents`<br>`GET /clients/template`<br>`GET /datatables`<br>`POST /clients/${clientId}/documents`<br>`POST /clients/${clientId}/images` |
| `#/clients/:clientId/actions/:name` | `ClientActionsComponent` | `GET /clients/${clientId}`<br>`GET /clients/${clientId}/charges/template`<br>`GET /clients/${clientId}/transferproposaldate`<br>`GET /clients/template`<br>`GET /collateral-management`<br>`GET /offices`<br>`GET /surveys`<br>`GET /surveys/scorecards/clients/${clientId}`<br>`GET /templates` |
| `#/clients/:clientId/address` | `AddressTabComponent` | `GET /client/${clientId}/addresses`<br>`GET /client/addresses/template`<br>`GET /fieldconfiguration/ADDRESS`<br>`PUT /client/${clientId}/addresses` |
| `#/clients/:clientId/charges/:chargeId` | `ViewChargeComponent` | `DELETE /clients/${clientId}/charges/${chargeId}`<br>`GET /clients/${clientId}/charges/${chargeId}`<br>`POST /clients/${chargeData.clientId}/charges/${chargeData.resourceType}`<br>`POST /clients/${transactionData.clientId}/transactions/${transactionData.transactionId}` |
| `#/clients/:clientId/charges/:chargeId/pay` | `ClientPayChargesComponent` | `GET /clients/${clientId}/charges/${chargeId}`<br>`POST /clients/${clientId}/charges/${chargeId}` |
| `#/clients/:clientId/charges/overview` | `ChargesOverviewComponent` | `GET /clients/${clientId}/charges` |
| `#/clients/:clientId/datatables/:datatableName` | `DatatableTabComponent` | `GET /datatables/${datatableName}/${clientId}` |
| `#/clients/:clientId/documents` | `DocumentsTabComponent` | `DELETE /clients/${parentEntityId}/documents/${documentId}`<br>`GET /clients/${clientId}/documents`<br>`GET /clients/${parentEntityId}/documents/${documentId}/attachment`<br>`POST /clients/${clientId}/documents` |
| `#/clients/:clientId/edit` | `EditClientComponent` | `GET /clients/${clientId}`<br>`PUT /clients/${clientId}` |
| `#/clients/:clientId/family-members` | `FamilyMembersTabComponent` | `DELETE /clients/${clientId}/familymembers/${familyMemberId}`<br>`GET /clients/${clientId}/familymembers` |
| `#/clients/:clientId/family-members/:familyMemberId/edit` | `EditFamilyMemberComponent` | `GET /clients/${clientId}/familymembers/${familyMemberId}`<br>`GET /clients/template` |
| `#/clients/:clientId/family-members/add` | `AddFamilyMemberComponent` | `GET /clients/template`<br>`POST /clients/${clientId}/familymembers` |
| `#/clients/:clientId/general` | `GeneralTabComponent` | `GET /clients/${clientId}/accounts`<br>`GET /clients/${clientId}/charges`<br>`GET /clients/${clientId}/collaterals/template` |
| `#/clients/:clientId/identities` | `IdentitiesTabComponent` | `DELETE /clients/${clientId}/identifiers/${identifierId}`<br>`GET /client_identifiers/${documentId}/documents`<br>`GET /client_identifiers/${parentEntityId}/documents/${documentId}/attachment`<br>`GET /clients/${clientId}/identifiers`<br>`GET /clients/${clientId}/identifiers/template`<br>`POST /client_identifiers/${identifierId}/documents`<br>`POST /clients/${clientId}/identifiers` |
| `#/clients/:clientId/notes` | `NotesTabComponent` | `DELETE /groups/${centerId}/notes/${noteId}`<br>`GET /clients/${clientId}/notes`<br>`POST /groups/${centerId}/notes`<br>`PUT /groups/${centerId}/notes/${noteId}` |
| `#/clients/create` | `CreateClientComponent` | `GET /clients/template`<br>`GET /fieldconfiguration/ADDRESS`<br>`POST /clients` |

## collaterals — Tài sản bảo đảm

| Route | Component | API |
| :--- | :--- | :--- |
| `#/clients/:clientId/client-collateral/:collateralId` | `ViewCollateralComponent` | `GET /clients/${clientId}/collaterals/template` |
| `#/clients/:clientId/client-collateral/:collateralId/edit` | `EditCollateralComponent` | `GET /clients/${clientId}/collaterals/template`<br>`PUT /clients/${clientId}/collaterals/${clientCollateralId}` |

## collections — Thu tiền

| Route | Component | API |
| :--- | :--- | :--- |
| `#/collections/individual-collection-sheet` | `IndividualCollectionSheetComponent` | `GET /offices`<br>`GET /staff`<br>`POST /collectionsheet` |

## fixed-deposits — fixed-deposits

| Route | Component | API |
| :--- | :--- | :--- |
| `#/clients/:clientId/fixed-deposits-accounts/:fixedDepositAccountId` | `—` | `GET /fixeddepositaccounts/${accountId}` |
| `#/clients/:clientId/fixed-deposits-accounts/:fixedDepositAccountId` | `FixedDepositAccountViewComponent` | `DELETE /fixeddepositaccounts/${accountId}`<br>`GET /datatables`<br>`GET /fixeddepositaccounts/${accountId}` |
| `#/clients/:clientId/fixed-deposits-accounts/:fixedDepositAccountId/actions/:name` | `FixedDepositsAccountActionsComponent` | `GET /fixeddepositaccounts/${accountId}/template`<br>`GET /fixeddepositaccounts/${accountId}/transactions/template`<br>`GET /savingsaccounts/${savingAccountId}/charges/template` |
| `#/clients/:clientId/fixed-deposits-accounts/:fixedDepositAccountId/charges` | `ChargesTabComponent` | `DELETE /savingsaccounts/${accountId}/charges/${chargeId}` |
| `#/clients/:clientId/fixed-deposits-accounts/:fixedDepositAccountId/datatables/:datatableName` | `DatatableTabsComponent` | `GET /datatables/${datatableName}/${accountId}` |
| `#/clients/:clientId/fixed-deposits-accounts/:fixedDepositAccountId/edit` | `EditFixedDepositAccountComponent` | `GET /fixeddepositaccounts/${accountId}` |
| `#/clients/:clientId/fixed-deposits-accounts/:fixedDepositAccountId/general` | `GeneralTabComponent` | — |
| `#/clients/:clientId/fixed-deposits-accounts/:fixedDepositAccountId/interest-rate-chart` | `InterestRateChartTabComponent` | — |
| `#/clients/:clientId/fixed-deposits-accounts/:fixedDepositAccountId/standing-instructions` | `StandingInstructionsTabComponent` | `DELETE /standinginstructions/${id}` |
| `#/clients/:clientId/fixed-deposits-accounts/:fixedDepositAccountId/transactions` | `TransactionsTabComponent` | — |
| `#/clients/:clientId/fixed-deposits-accounts/:fixedDepositAccountId/transactions/:id` | `ViewTransactionComponent` | `GET /fixeddepositaccounts/${accountId}/transactions/${transactionId}` |
| `#/clients/:clientId/fixed-deposits-accounts/create` | `CreateFixedDepositAccountComponent` | `GET /fixeddepositaccounts/template`<br>`POST /fixeddepositaccounts` |

## groups — Nhóm

| Route | Component | API |
| :--- | :--- | :--- |
| `#/groups` | `GroupsComponent` | — |
| `#/groups/:groupId` | `—` | `GET /groups/${groupId}` |
| `#/groups/:groupId` | `GroupsViewComponent` | `DELETE /groups/${groupId}`<br>`GET /datatables`<br>`GET /groups/${groupId}` |
| `#/groups/:groupId/actions/:action` | `GroupActionsComponent` | `GET /groups/${groupId}`<br>`GET /groups/${groupId}/calendars/${calendarId}`<br>`GET /groups/${groupId}/calendars/template`<br>`GET /groups/template` |
| `#/groups/:groupId/committee` | `CommitteeTabComponent` | `POST /groups/${groupId}` |
| `#/groups/:groupId/committee/add-role` | `AddRoleComponent` | `GET /groups/${groupId}` |
| `#/groups/:groupId/datatables/:datatableName` | `DatatableTabsComponent` | `GET /datatables/${datatableName}/${groupId}` |
| `#/groups/:groupId/edit` | `EditGroupComponent` | `GET /groups/${groupId}`<br>`PUT /groups/${groupId}` |
| `#/groups/:groupId/general` | `GeneralTabComponent` | `GET /groups/${groupId}/accounts`<br>`GET /runreports/GroupSummaryCounts` |
| `#/groups/:groupId/notes` | `NotesTabComponent` | `DELETE /groups/${centerId}/notes/${noteId}`<br>`GET /groups/${groupId}/notes`<br>`POST /groups/${centerId}/notes`<br>`PUT /groups/${centerId}/notes/${noteId}` |
| `#/groups/create` | `CreateGroupComponent` | `GET /groups/template`<br>`GET /offices`<br>`POST /groups` |

## home — Trang chủ

| Route | Component | API |
| :--- | :--- | :--- |
| `#/dashboard` | `DashboardComponent` | `GET /offices` |
| `#/home` | `HomeComponent` | — |

## loans — Khoản vay

| Route | Component | API |
| :--- | :--- | :--- |
| `#/clients/:clientId/loans-accounts/:loanId` | `LoansViewComponent` | `GET /configurations/name/${configurationName}`<br>`GET /datatables`<br>`GET /loans/${loanId}` |
| `#/clients/:clientId/loans-accounts/:loanId/accountdetail` | `AccountDetailsComponent` | — |
| `#/clients/:clientId/loans-accounts/:loanId/actions/:action` | `LoanAccountActionsComponent` | `GET /loans/${loanId}`<br>`GET /loans/${loanId}/charges/template`<br>`GET /loans/${loanId}/collaterals/template`<br>`GET /loans/${loanId}/guarantors/template`<br>`GET /loans/${loanId}/template`<br>`GET /loans/${loanId}/transactions/template`<br>`GET /rescheduleloans/template`<br>`GET /templates` |
| `#/clients/:clientId/loans-accounts/:loanId/charges` | `ChargesTabComponent` | `DELETE /savingsaccounts/${accountId}/charges/${chargeId}` |
| `#/clients/:clientId/loans-accounts/:loanId/charges/:id` | `ViewChargeComponent` | `DELETE /clients/${clientId}/charges/${chargeId}`<br>`GET /clients/${clientId}/charges/${chargeId}`<br>`GET /loans/${accountId}/charges/${chargeId}`<br>`GET /loans/${loanId}`<br>`POST /clients/${chargeData.clientId}/charges/${chargeData.resourceType}`<br>`POST /clients/${transactionData.clientId}/transactions/${transactionData.transactionId}` |
| `#/clients/:clientId/loans-accounts/:loanId/charges/:id/adjustment` | `AdjustLoanChargeComponent` | `GET /loans/${accountId}/charges/${chargeId}`<br>`GET /loans/${loanId}`<br>`GET /paymenttypes` |
| `#/clients/:clientId/loans-accounts/:loanId/datatables/:datatableName` | `DatatableTabComponent` | `GET /datatables/${datatableName}/${loanId}` |
| `#/clients/:clientId/loans-accounts/:loanId/delinquencytags` | `—` | `GET /loans/${loanId}`<br>`GET /loans/${loanId}/delinquency-actions`<br>`GET /loans/${loanId}/delinquencytags` |
| `#/clients/:clientId/loans-accounts/:loanId/delinquencytags` | `LoanDelinquencyTagsTabComponent` | `POST /loans/${loanId}/delinquency-actions` |
| `#/clients/:clientId/loans-accounts/:loanId/edit-loans-account` | `EditLoansAccountComponent` | `GET /loans/${loanId}`<br>`PUT /loans/${loanId}` |
| `#/clients/:clientId/loans-accounts/:loanId/external-asset-owner` | `ExternalAssetOwnerTabComponent` | `GET ${this.basePath}/transfers`<br>`GET ${this.basePath}/transfers/active-transfer` |
| `#/clients/:clientId/loans-accounts/:loanId/floating-interest-rates` | `FloatingInterestRatesComponent` | — |
| `#/clients/:clientId/loans-accounts/:loanId/general` | `GeneralTabComponent` | `GET /datatables`<br>`GET /loans/${loanId}` |
| `#/clients/:clientId/loans-accounts/:loanId/loan-collateral` | `LoanCollateralTabComponent` | `GET /loans/${loanId}/collaterals` |
| `#/clients/:clientId/loans-accounts/:loanId/loan-documents` | `LoanDocumentsTabComponent` | `DELETE /loans/${loanId}/documents/${documentId}`<br>`GET /loans/${loanId}/documents`<br>`GET /loans/${parentEntityId}/documents/${documentId}/attachment`<br>`POST /loans/${loanId}/documents` |
| `#/clients/:clientId/loans-accounts/:loanId/loan-reschedules` | `—` | `GET /rescheduleloans` |
| `#/clients/:clientId/loans-accounts/:loanId/loan-reschedules` | `RescheduleLoanTabComponent` | — |
| `#/clients/:clientId/loans-accounts/:loanId/loan-tranche-details` | `LoanTrancheDetailsComponent` | — |
| `#/clients/:clientId/loans-accounts/:loanId/notes` | `NotesTabComponent` | `DELETE /groups/${centerId}/notes/${noteId}`<br>`GET /loans/${loanId}/notes`<br>`POST /groups/${centerId}/notes`<br>`PUT /groups/${centerId}/notes/${noteId}` |
| `#/clients/:clientId/loans-accounts/:loanId/original-schedule` | `OriginalScheduleTabComponent` | — |
| `#/clients/:clientId/loans-accounts/:loanId/overdue-charges` | `OverdueChargesTabComponent` | — |
| `#/clients/:clientId/loans-accounts/:loanId/repayment-schedule` | `RepaymentScheduleTabComponent` | — |
| `#/clients/:clientId/loans-accounts/:loanId/standing-instruction` | `StandingInstructionsTabComponent` | `DELETE /standinginstructions/${id}` |
| `#/clients/:clientId/loans-accounts/:loanId/term-variations` | `LoanTermVariationsTabComponent` | `DELETE /loans/${loanId}/interest-pauses/${variationId}`<br>`GET /loans/${loanId}`<br>`GET /loans/${loanId}/interest-pauses`<br>`PUT /loans/${loanId}/interest-pauses/${variationId}` |
| `#/clients/:clientId/loans-accounts/:loanId/transactions` | `TransactionsTabComponent` | — |
| `#/clients/:clientId/loans-accounts/:loanId/transactions/:id` | `—` | `GET /loans/${loanId}` |
| `#/clients/:clientId/loans-accounts/:loanId/transactions/:id` | `ViewTransactionComponent` | `GET /loans/${accountId}/transactions/${transactionId}` |
| `#/clients/:clientId/loans-accounts/:loanId/transactions/:id/edit` | `EditTransactionComponent` | `GET /loans/${accountId}/transactions/${transactionId}` |
| `#/clients/:clientId/loans-accounts/:loanId/transactions/:id/reciept` | `ViewRecieptComponent` | `GET /runreports/${reportName}` |
| `#/clients/:clientId/loans-accounts/:loanId/transactions/export` | `ExportTransactionsComponent` | — |
| `#/clients/:clientId/loans-accounts/create` | `CreateLoansAccountComponent` | `GET /clients/${clientId}/collaterals/template`<br>`GET /loans/template`<br>`POST /loans` |
| `#/clients/:clientId/loans-accounts/edit-loans-account` | `EditLoansAccountComponent` | `GET /loans/${loanId}`<br>`PUT /loans/${loanId}` |
| `#/clients/:clientId/loans-accounts/glim-account/:glimId` | `GlimAccountComponent` | `GET /groups/${groupId}/accounts`<br>`GET /loans/glimAccount/${glimId}` |
| `#/clients/:clientId/loans-accounts/glim-account/create` | `CreateGlimAccountComponent` | `GET /clients/${clientId}/collaterals/template`<br>`GET /groups/${groupId}`<br>`GET /loans/template`<br>`POST /batches` |

## login — Đăng nhập

| Route | Component | API |
| :--- | :--- | :--- |
| `#/login` | `LoginComponent` | — |

## navigation — Điều hướng

| Route | Component | API |
| :--- | :--- | :--- |
| `#/navigation` | `NavigationComponent` | `GET /centers/${centerId}`<br>`GET /centers/${centerId}/accounts`<br>`GET /clients/${clientId}`<br>`GET /clients/${clientId}/accounts`<br>`GET /groups/${groupId}`<br>`GET /groups/${groupId}/accounts`<br>`GET /offices`<br>`GET /runreports/GroupNamesByStaff`<br>`GET /runreports/GroupSummaryCounts`<br>`GET /staff` |

## notifications — Thông báo

| Route | Component | API |
| :--- | :--- | :--- |
| `#/notifications` | `NotificationsPageComponent` | `GET /notifications` |

## organization — Tổ chức

| Route | Component | API |
| :--- | :--- | :--- |
| `#/organization` | `OrganizationComponent` | — |
| `#/organization/adhoc-query` | `AdhocQueryComponent` | `GET /adhocquery` |
| `#/organization/adhoc-query/:id` | `ViewAdhocQueryComponent` | `DELETE /adhocquery/${adhocQueryId}`<br>`GET /adhocquery/${adhocQueryId}` |
| `#/organization/adhoc-query/:id/edit` | `EditAdhocQueryComponent` | `GET /adhocquery/${adhocQueryId}` |
| `#/organization/adhoc-query/create` | `CreateAdhocQueryComponent` | `GET /adhocquery/template`<br>`POST /adhocquery` |
| `#/organization/bulk-import` | `BulkImportComponent` | — |
| `#/organization/bulk-import/:import-name` | `ViewBulkImportComponent` | `GET /imports`<br>`GET /imports/downloadOutputTemplate`<br>`GET /offices`<br>`GET /staff` |
| `#/organization/bulkloan` | `BulkLoanReassignmnetComponent` | `GET /loans/loanreassignment/template`<br>`GET /offices`<br>`POST /loans/loanreassignment` |
| `#/organization/currencies` | `—` | `GET /currencies` |
| `#/organization/currencies` | `CurrenciesComponent` | — |
| `#/organization/currencies/manage` | `ManageCurrenciesComponent` | `PUT /currencies` |
| `#/organization/employees` | `EmployeesComponent` | `GET /staff` |
| `#/organization/employees/:id` | `ViewEmployeeComponent` | `GET /staff/${employeeId}` |
| `#/organization/employees/:id/edit` | `EditEmployeeComponent` | `GET /staff/${employeeId}`<br>`PUT /staff/${employeeId}` |
| `#/organization/employees/create` | `CreateEmployeeComponent` | `GET /offices`<br>`POST /staff` |
| `#/organization/entity-data-table-checks` | `EntityDataTableChecksComponent` | `DELETE /entityDatatableChecks/${entityDataTableCheckId}`<br>`GET /entityDatatableChecks` |
| `#/organization/entity-data-table-checks/create` | `CreateEnityDataTableChecksComponent` | `GET /entityDatatableChecks/template`<br>`POST /entityDatatableChecks` |
| `#/organization/fund-mapping` | `FundMappingComponent` | `GET /search/template`<br>`POST /search/advance` |
| `#/organization/holidays` | `HolidaysComponent` | `GET /holidays`<br>`GET /offices` |
| `#/organization/holidays/:id` | `ViewHolidaysComponent` | `DELETE /holidays/${holidayId}`<br>`GET /holidays/${holidayId}`<br>`POST /holidays/${holidayId}` |
| `#/organization/holidays/:id/edit` | `EditHolidayComponent` | `GET /holidays/${holidayId}`<br>`GET /holidays/template`<br>`PUT /holidays/${holidayId}` |
| `#/organization/holidays/create` | `CreateHolidayComponent` | `GET /holidays/template`<br>`GET /offices`<br>`POST /holidays` |
| `#/organization/investors` | `InvestorsComponent` | `POST ${this.basePath}/search` |
| `#/organization/manage-funds` | `ManageFundsComponent` | `GET /funds`<br>`POST /funds`<br>`PUT /funds/${fundId}` |
| `#/organization/manage-funds/:id` | `—` | `GET /funds/${fundId}` |
| `#/organization/manage-funds/:id` | `ViewFundComponent` | `GET /funds/${fundId}` |
| `#/organization/manage-funds/:id/edit` | `EditFundComponent` | `GET /funds/${fundId}`<br>`PUT /funds/${fundId}` |
| `#/organization/manage-funds/create` | `CreateFundComponent` | `POST /funds` |
| `#/organization/offices` | `OfficesComponent` | `GET /offices` |
| `#/organization/offices/:officeId` | `ViewOfficeComponent` | `GET /datatables` |
| `#/organization/offices/:officeId/datatables/:datatableName` | `DatatableTabsComponent` | `GET /datatables/${datatableName}/${entityId}` |
| `#/organization/offices/:officeId/edit` | `EditOfficeComponent` | `GET /offices/${officeId}`<br>`PUT /offices/${officeId}` |
| `#/organization/offices/:officeId/general` | `GeneralTabComponent` | `GET /offices/${officeId}` |
| `#/organization/offices/create` | `CreateOfficeComponent` | `GET /offices`<br>`POST /offices` |
| `#/organization/password-preferences` | `PasswordPreferencesComponent` | `GET /passwordpreferences/template`<br>`PUT /passwordpreferences` |
| `#/organization/payment-types` | `PaymentTypesComponent` | `DELETE /paymenttypes/${paymentTypeId}`<br>`GET /paymenttypes` |
| `#/organization/payment-types/:id/edit` | `EditPaymentTypeComponent` | `GET /paymenttypes`<br>`PUT /paymenttypes/${paymentTypeId}` |
| `#/organization/payment-types/create` | `CreatePaymentTypeComponent` | `POST /paymenttypes` |
| `#/organization/provisioning-criteria` | `LoanProvisioningCriteriaComponent` | `GET /provisioningcriteria` |
| `#/organization/provisioning-criteria/:id` | `ViewLoanProvisioningCriteriaComponent` | `DELETE /provisioningcriteria/${criteriaId}`<br>`GET /provisioningcriteria/${provisioningId}` |
| `#/organization/provisioning-criteria/:id/edit` | `EditLoanProvisioningCriteriaComponent` | `GET /provisioningcriteria/${provisioningId}` |
| `#/organization/provisioning-criteria/create` | `CreateLoanProvisioningCriteriaComponent` | `GET /provisioningcriteria/template`<br>`POST /provisioningcriteria` |
| `#/organization/sms-campaigns` | `SmsCampaignsComponent` | `GET /smscampaigns` |
| `#/organization/sms-campaigns/:id` | `—` | `GET /smscampaigns/${campaignId}` |
| `#/organization/sms-campaigns/:id` | `ViewCampaignComponent` | `DELETE /smscampaigns/${campaignId}`<br>`GET /sms/${SMS.id}/messageByStatus` |
| `#/organization/sms-campaigns/:id/edit` | `EditCampaignComponent` | `GET /smscampaigns/template`<br>`PUT /smscampaigns/${campaignId}` |
| `#/organization/sms-campaigns/create` | `CreateCampaignComponent` | `GET /smscampaigns/template`<br>`POST /smscampaigns` |
| `#/organization/standing-instructions-history` | `StandingInstructionsHistoryComponent` | `GET /standinginstructionrunhistory`<br>`GET /standinginstructions/template` |
| `#/organization/tellers` | `TellersComponent` | `GET /tellers` |
| `#/organization/tellers/:id` | `ViewTellerComponent` | `DELETE /tellers/${tellerId}`<br>`GET /tellers/${tellerId}` |
| `#/organization/tellers/:id/cashiers` | `CashiersComponent` | `GET /tellers/${tellerId}/cashiers` |
| `#/organization/tellers/:id/cashiers/:id` | `ViewCashierComponent` | `DELETE /tellers/${tellerId}/cashiers/${cashierId}`<br>`GET /tellers/${tellerId}/cashiers/${cashierId}` |
| `#/organization/tellers/:id/cashiers/:id/allocate` | `AllocateCashComponent` | `GET /tellers/${tellerId}/cashiers/${cashierId}/transactions/template` |
| `#/organization/tellers/:id/cashiers/:id/edit` | `EditCashierComponent` | `GET /tellers/${tellerId}/cashiers/${cashierId}`<br>`GET /tellers/${tellerId}/cashiers/template` |
| `#/organization/tellers/:id/cashiers/:id/settle` | `SettleCashComponent` | `GET /tellers/${tellerId}/cashiers/${cashierId}/transactions/template` |
| `#/organization/tellers/:id/cashiers/:id/transactions` | `TransactionsComponent` | `GET /currencies` |
| `#/organization/tellers/:id/cashiers/create` | `CreateCashierComponent` | `GET /tellers/${tellerId}/cashiers/template`<br>`POST /tellers/${tellerId}/cashiers` |
| `#/organization/tellers/:id/edit` | `EditTellerComponent` | `GET /offices`<br>`GET /tellers/${tellerId}`<br>`PUT /tellers/${tellerId}` |
| `#/organization/tellers/create` | `CreateTellerComponent` | `GET /offices`<br>`POST /tellers` |
| `#/organization/working-days` | `WorkingDaysComponent` | `GET /workingdays`<br>`PUT /workingdays` |

## products — Sản phẩm

| Route | Component | API |
| :--- | :--- | :--- |
| `#/products` | `ProductsComponent` | — |
| `#/products/charges` | `ChargesComponent` | `GET /charges` |
| `#/products/charges/:id` | `—` | `GET /charges/${selectedCharge}` |
| `#/products/charges/:id` | `ViewChargeComponent` | `DELETE /clients/${clientId}/charges/${chargeId}`<br>`GET /charges/${selectedCharge}`<br>`GET /clients/${clientId}/charges/${chargeId}`<br>`POST /clients/${chargeData.clientId}/charges/${chargeData.resourceType}`<br>`POST /clients/${transactionData.clientId}/transactions/${transactionData.transactionId}` |
| `#/products/charges/:id/edit` | `EditChargeComponent` | `PUT /charges/${chargeId}` |
| `#/products/charges/create` | `CreateChargeComponent` | `GET /charges/template`<br>`POST /charges` |
| `#/products/collaterals` | `CollateralsComponent` | `GET /collateral-management` |
| `#/products/collaterals/:id` | `—` | `GET /collateral-management/${collateralId}` |
| `#/products/collaterals/:id` | `ViewCollateralComponent` | `GET /collateral-management/${collateralId}` |
| `#/products/collaterals/:id/edit` | `EditCollateralComponent` | `GET /collateral-management/${collateralId}`<br>`GET /collateral-management/template`<br>`PUT /clients/${clientId}/collaterals/${clientCollateralId}` |
| `#/products/collaterals/create` | `CreateCollateralComponent` | `GET /collateral-management/template`<br>`POST /collateral-management` |
| `#/products/delinquency-bucket-configurations` | `ManageDelinquencyBucketsComponent` | — |
| `#/products/delinquency-bucket-configurations/buckets` | `DelinquencyBucketComponent` | `GET /delinquency/buckets`<br>`GET /delinquency/buckets/${delinquencyBucketId}` |
| `#/products/delinquency-bucket-configurations/buckets/:bucketId` | `—` | `GET /delinquency/buckets`<br>`GET /delinquency/buckets/${delinquencyBucketId}` |
| `#/products/delinquency-bucket-configurations/buckets/:bucketId` | `ViewBucketComponent` | `DELETE /delinquency/buckets/${delinquencyBucketId}`<br>`GET /delinquency/buckets`<br>`GET /delinquency/buckets/${delinquencyBucketId}` |
| `#/products/delinquency-bucket-configurations/buckets/:bucketId/edit` | `EditBucketComponent` | `GET /delinquency/buckets`<br>`GET /delinquency/buckets/${delinquencyBucketId}`<br>`GET /delinquency/ranges`<br>`GET /delinquency/ranges/${delinquencyRateId}`<br>`PUT /delinquency/buckets/${delinquencyBucketId}` |
| `#/products/delinquency-bucket-configurations/buckets/create` | `CreateBucketComponent` | `GET /delinquency/ranges`<br>`GET /delinquency/ranges/${delinquencyRateId}`<br>`POST /delinquency/buckets` |
| `#/products/delinquency-bucket-configurations/ranges` | `DelinquencyRangeComponent` | `GET /delinquency/ranges`<br>`GET /delinquency/ranges/${delinquencyRateId}` |
| `#/products/delinquency-bucket-configurations/ranges/:rangeId` | `—` | `GET /delinquency/ranges`<br>`GET /delinquency/ranges/${delinquencyRateId}` |
| `#/products/delinquency-bucket-configurations/ranges/:rangeId` | `ViewRangeComponent` | `DELETE /delinquency/ranges/${delinquencyRateId}`<br>`GET /delinquency/ranges`<br>`GET /delinquency/ranges/${delinquencyRateId}` |
| `#/products/delinquency-bucket-configurations/ranges/:rangeId/edit` | `EditRangeComponent` | `GET /delinquency/ranges`<br>`GET /delinquency/ranges/${delinquencyRateId}`<br>`PUT /delinquency/ranges/${delinquencyRateId}` |
| `#/products/delinquency-bucket-configurations/ranges/create` | `CreateRangeComponent` | `POST /delinquency/ranges` |
| `#/products/fixed-deposit-products` | `FixedDepositProductsComponent` | `GET /fixeddepositproducts` |
| `#/products/fixed-deposit-products/:productId` | `ViewFixedDepositProductComponent` | `GET /datatables` |
| `#/products/fixed-deposit-products/:productId/datatables/:datatableName` | `FixedDepositDatatableTabComponent` | `GET /datatables/${datatableName}/${entityId}` |
| `#/products/fixed-deposit-products/:productId/edit` | `EditFixedDepositProductComponent` | `GET /fixeddepositproducts/${fixedDepositProductId}` |
| `#/products/fixed-deposit-products/:productId/general` | `FixedDepositGeneralTabComponent` | `GET /fixeddepositproducts/${fixedDepositProductId}` |
| `#/products/fixed-deposit-products/create` | `CreateFixedDepositProductComponent` | `GET /fixeddepositproducts/template`<br>`POST /fixeddepositproducts` |
| `#/products/floating-rates` | `FloatingRatesComponent` | `GET /floatingrates` |
| `#/products/floating-rates/:id` | `—` | `GET /floatingrates/${floatingRateId}` |
| `#/products/floating-rates/:id` | `ViewFloatingRateComponent` | `GET /floatingrates/${floatingRateId}` |
| `#/products/floating-rates/:id/edit` | `EditFloatingRateComponent` | `GET /floatingrates/${floatingRateId}` |
| `#/products/floating-rates/create` | `CreateFloatingRateComponent` | `POST /floatingrates` |
| `#/products/loan-products` | `LoanProductsComponent` | `GET /loanproducts` |
| `#/products/loan-products/:productId` | `ViewLoanProductComponent` | `GET /datatables` |
| `#/products/loan-products/:productId/datatables/:datatableName` | `DatatableTabComponent` | `GET /datatables/${datatableName}/${entityId}` |
| `#/products/loan-products/:productId/edit` | `EditLoanProductComponent` | `GET /configurations`<br>`GET /loanproducts/${loanProductId}`<br>`PUT /loanproducts/${loanProductId}` |
| `#/products/loan-products/:productId/general` | `GeneralTabComponent` | `GET /loanproducts/${loanProductId}` |
| `#/products/loan-products/create` | `CreateLoanProductComponent` | `GET /configurations`<br>`GET /loanproducts/template`<br>`POST /loanproducts` |
| `#/products/products-mix` | `ProductsMixComponent` | `GET /loanproducts` |
| `#/products/products-mix/:id` | `—` | `GET /loanproducts/${productId}/productmix` |
| `#/products/products-mix/:id` | `ViewProductMixComponent` | `DELETE /loanproducts/${productMixId}/productmix`<br>`GET /loanproducts/${productId}/productmix` |
| `#/products/products-mix/:id/edit` | `EditProductMixComponent` | `GET /loanproducts/${productId}/productmix`<br>`PUT /loanproducts/${productMixId}/productmix` |
| `#/products/products-mix/create` | `CreateProductMixComponent` | `GET /loanproducts/${productMixId}/productmix`<br>`GET /loanproducts/template`<br>`POST /loanproducts/${productMixId}/productmix` |
| `#/products/recurring-deposit-products` | `RecurringDepositProductsComponent` | `GET /recurringdepositproducts` |
| `#/products/recurring-deposit-products/:productId` | `ViewRecurringDepositProductComponent` | `GET /datatables` |
| `#/products/recurring-deposit-products/:productId/datatables/:datatableName` | `RecurringDepositDatatableTabComponent` | `GET /datatables/${datatableName}/${entityId}` |
| `#/products/recurring-deposit-products/:productId/edit` | `EditRecurringDepositProductComponent` | `GET /recurringdepositproducts/${recurringDepositProductId}` |
| `#/products/recurring-deposit-products/:productId/general` | `RecurringDepositGeneralTabComponent` | `GET /recurringdepositproducts/${recurringDepositProductId}` |
| `#/products/recurring-deposit-products/create` | `CreateRecurringDepositProductComponent` | `GET /recurringdepositproducts/template`<br>`POST /recurringdepositproducts` |
| `#/products/saving-products` | `SavingProductsComponent` | `GET /savingsproducts` |
| `#/products/saving-products/:productId` | `—` | `GET /datatables` |
| `#/products/saving-products/:productId` | `ViewSavingProductComponent` | — |
| `#/products/saving-products/:productId/datatables/:datatableName` | `SavingProductDatatableTabComponent` | `GET /datatables/${datatableName}/${entityId}` |
| `#/products/saving-products/:productId/edit` | `EditSavingProductComponent` | `GET /savingsproducts/${savingProductId}` |
| `#/products/saving-products/:productId/general` | `SavingProductGeneralTabComponent` | `GET /savingsproducts/${savingProductId}` |
| `#/products/saving-products/create` | `CreateSavingProductComponent` | `GET /savingsproducts/template`<br>`POST /savingsproducts` |
| `#/products/share-products` | `ShareProductsComponent` | `GET /products/share` |
| `#/products/share-products/:productId` | `—` | `GET /datatables` |
| `#/products/share-products/:productId` | `ViewShareProductComponent` | — |
| `#/products/share-products/:productId/datatables/:datatableName` | `ShareProductDatatableTabComponent` | `GET /datatables/${datatableName}/${entityId}` |
| `#/products/share-products/:productId/dividends` | `ShareProductsDividendsComponent` | `GET /shareproduct/${shareProductId}/dividend` |
| `#/products/share-products/:productId/dividends/:dividendId` | `ViewDividendComponent` | `GET /shareproduct/${shareProductId}/dividend/${dividendId}` |
| `#/products/share-products/:productId/dividends/create` | `CreateDividendComponent` | `POST /shareproduct/${shareProductId}/dividend` |
| `#/products/share-products/:productId/edit` | `EditShareProductComponent` | `GET /products/share/${shareProductId}` |
| `#/products/share-products/:productId/general` | `ShareProductGeneralTabComponent` | — |
| `#/products/share-products/create` | `CreateShareProductComponent` | `GET /products/share/template`<br>`POST /products/share` |
| `#/products/tax-configurations` | `ManageTaxConfigurationsComponent` | — |
| `#/products/tax-configurations/tax-components` | `ManageTaxComponentsComponent` | `GET /taxes/component` |
| `#/products/tax-configurations/tax-components/:id` | `—` | `GET /taxes/component/${taxComponentId}` |
| `#/products/tax-configurations/tax-components/:id` | `ViewTaxComponentComponent` | `GET /taxes/component/${taxComponentId}` |
| `#/products/tax-configurations/tax-components/:id/edit` | `EditTaxComponentComponent` | `GET /taxes/component/${taxComponentId}`<br>`PUT /taxes/component/${taxComponentId}` |
| `#/products/tax-configurations/tax-components/create` | `CreateTaxComponentComponent` | `GET /taxes/component/template`<br>`POST /taxes/component` |
| `#/products/tax-configurations/tax-groups` | `ManageTaxGroupsComponent` | `GET /taxes/group` |
| `#/products/tax-configurations/tax-groups/:id` | `—` | `GET /taxes/group/${taxGroupId}` |
| `#/products/tax-configurations/tax-groups/:id` | `ViewTaxGroupComponent` | `GET /taxes/group/${taxGroupId}` |
| `#/products/tax-configurations/tax-groups/:id/edit` | `EditTaxGroupComponent` | `GET /taxes/group/${taxGroupId}`<br>`PUT /taxes/group/${taxGroupId}` |
| `#/products/tax-configurations/tax-groups/create` | `CreateTaxGroupComponent` | `GET /taxes/group/template`<br>`POST /taxes/group` |

## profile — Hồ sơ

| Route | Component | API |
| :--- | :--- | :--- |
| `#/profile` | `ProfileComponent` | `PUT /users/${userId}` |

## recurring-deposits — recurring-deposits

| Route | Component | API |
| :--- | :--- | :--- |
| `#/clients/:clientId/recurring-deposits-accounts/:recurringDepositAccountId` | `RecurringDepositsAccountViewComponent` | `GET /datatables`<br>`GET /recurringdepositaccounts/${recurringDepositAccountId}` |
| `#/clients/:clientId/recurring-deposits-accounts/:recurringDepositAccountId/actions/:name` | `RecurringDepositsAccountActionsComponent` | `GET /recurringdepositaccounts/${accountId}/template`<br>`GET /recurringdepositaccounts/${accountId}/transactions/template`<br>`GET /savingsaccounts/${savingAccountId}/charges/template` |
| `#/clients/:clientId/recurring-deposits-accounts/:recurringDepositAccountId/charges` | `ChargesTabComponent` | `DELETE /savingsaccounts/${accountId}/charges/${chargeId}` |
| `#/clients/:clientId/recurring-deposits-accounts/:recurringDepositAccountId/datatables/:datatableName` | `DatatableTabsComponent` | `GET /datatables/${datatableName}/${accountId}` |
| `#/clients/:clientId/recurring-deposits-accounts/:recurringDepositAccountId/edit-recurring-deposit-account` | `EditRecurringDepositAccountComponent` | `GET /recurringdepositaccounts/${accountId}` |
| `#/clients/:clientId/recurring-deposits-accounts/:recurringDepositAccountId/general` | `GeneralTabComponent` | — |
| `#/clients/:clientId/recurring-deposits-accounts/:recurringDepositAccountId/interest-rate-chart` | `InterestRateChartTabComponent` | — |
| `#/clients/:clientId/recurring-deposits-accounts/:recurringDepositAccountId/standing-instructions-tab` | `StandingInstructionsTabComponent` | `DELETE /standinginstructions/${id}` |
| `#/clients/:clientId/recurring-deposits-accounts/:recurringDepositAccountId/transactions` | `TransactionsTabComponent` | — |
| `#/clients/:clientId/recurring-deposits-accounts/:recurringDepositAccountId/transactions/:id` | `ViewTransactionComponent` | `GET /recurringdepositaccounts/${accountId}/transactions/${transactionId}` |
| `#/clients/:clientId/recurring-deposits-accounts/:recurringDepositAccountId/transactions/:id/edit` | `EditTransactionComponent` | `GET /recurringdepositaccounts/${accountId}/transactions/${transactionId}` |
| `#/clients/:clientId/recurring-deposits-accounts/create-recurring-deposits-account` | `CreateRecurringDepositsAccountComponent` | `GET /recurringdepositaccounts/template`<br>`POST /recurringdepositaccounts` |

## reports — Báo cáo

| Route | Component | API |
| :--- | :--- | :--- |
| `#/reports` | `—` | `GET /reports` |
| `#/reports` | `ReportsComponent` | — |
| `#/reports/:filter` | `ReportsComponent` | — |
| `#/reports/run/:name` | `RunReportComponent` | `GET /configurations`<br>`GET /runreports/${reportName}` |

## savings — Tiết kiệm

| Route | Component | API |
| :--- | :--- | :--- |
| `#/clients/:clientId/savings-accounts/:savingAccountId` | `SavingsAccountViewComponent` | `DELETE /savingsaccounts/${accountId}`<br>`GET /datatables`<br>`GET /savingsaccounts/${accountId}`<br>`POST /savingsaccounts/${accountId}` |
| `#/clients/:clientId/savings-accounts/:savingAccountId/actions/:name` | `SavingAccountActionsComponent` | `GET /savingsaccounts/${accountId}`<br>`GET /savingsaccounts/${savingAccountId}/charges/template`<br>`GET /savingsaccounts/${savingAccountId}/transactions/template` |
| `#/clients/:clientId/savings-accounts/:savingAccountId/charges` | `ChargesTabComponent` | `DELETE /savingsaccounts/${accountId}/charges/${chargeId}` |
| `#/clients/:clientId/savings-accounts/:savingAccountId/charges/:id` | `ViewChargeComponent` | `DELETE /clients/${clientId}/charges/${chargeId}`<br>`GET /clients/${clientId}/charges/${chargeId}`<br>`GET /savingsaccounts/${accountId}`<br>`GET /savingsaccounts/${accountId}/charges/${chargeId}`<br>`POST /clients/${chargeData.clientId}/charges/${chargeData.resourceType}`<br>`POST /clients/${transactionData.clientId}/transactions/${transactionData.transactionId}` |
| `#/clients/:clientId/savings-accounts/:savingAccountId/datatables/:datatableName` | `DatatableTabsComponent` | `GET /datatables/${datatableName}/${accountId}` |
| `#/clients/:clientId/savings-accounts/:savingAccountId/documents` | `SavingsDocumentsTabComponent` | `DELETE /savings/${savingAccountId}/documents/${documentId}`<br>`GET /savings/${parentEntityId}/documents/${documentId}/attachment`<br>`GET /savings/${savingAccountId}/documents`<br>`POST /savings/${savingAccountId}/documents` |
| `#/clients/:clientId/savings-accounts/:savingAccountId/edit` | `EditSavingsAccountComponent` | `GET /savingsaccounts/${accountId}` |
| `#/clients/:clientId/savings-accounts/:savingAccountId/general` | `GeneralTabComponent` | — |
| `#/clients/:clientId/savings-accounts/:savingAccountId/notes` | `NotesTabComponent` | `DELETE /groups/${centerId}/notes/${noteId}`<br>`GET /savings/${savingAccountId}/notes`<br>`POST /groups/${centerId}/notes`<br>`PUT /groups/${centerId}/notes/${noteId}` |
| `#/clients/:clientId/savings-accounts/:savingAccountId/standing-instructions` | `StandingInstructionsTabComponent` | `DELETE /standinginstructions/${id}` |
| `#/clients/:clientId/savings-accounts/:savingAccountId/transactions` | `TransactionsTabComponent` | — |
| `#/clients/:clientId/savings-accounts/:savingAccountId/transactions/:id` | `ViewTransactionComponent` | `GET /datatables` |
| `#/clients/:clientId/savings-accounts/:savingAccountId/transactions/:id/datatables/:datatableName` | `DatatableTransactionTabComponent` | `GET /datatables/${datatableName}/${transactionId}` |
| `#/clients/:clientId/savings-accounts/:savingAccountId/transactions/:id/edit` | `EditTransactionComponent` | `GET /savingsaccounts/${accountId}/transactions/${transactionId}` |
| `#/clients/:clientId/savings-accounts/:savingAccountId/transactions/:id/general` | `SavingsTransactionGeneralTabComponent` | `GET /savingsaccounts/${accountId}/transactions/${transactionId}` |
| `#/clients/:clientId/savings-accounts/:savingAccountId/transactions/:id/reciept` | `ViewRecieptComponent` | `GET /runreports/${reportName}` |
| `#/clients/:clientId/savings-accounts/:savingAccountId/transactions/export` | `ExportTransactionsComponent` | — |
| `#/clients/:clientId/savings-accounts/create` | `CreateSavingsAccountComponent` | `GET /savingsaccounts/template`<br>`POST /savingsaccounts` |
| `#/clients/:clientId/savings-accounts/gsim-account/:savingAccountId` | `GsimAccountComponent` | `GET /groups/${groupId}/accounts`<br>`GET /groups/${groupId}/gsimaccounts`<br>`GET /savingsaccounts/${accountId}` |
| `#/clients/:clientId/savings-accounts/gsim-account/create` | `CreateGsimAccountComponent` | `GET /groups/${groupId}`<br>`GET /savingsaccounts/template`<br>`POST /savingsaccounts/gsim` |

## search — Tìm kiếm

| Route | Component | API |
| :--- | :--- | :--- |
| `#/search` | `SearchPageComponent` | `GET /search` |

## settings — Cài đặt

| Route | Component | API |
| :--- | :--- | :--- |
| `#/settings` | `SettingsComponent` | — |

## shares — Cổ phần

| Route | Component | API |
| :--- | :--- | :--- |
| `#/clients/:clientId/shares-accounts/:shareAccountId` | `SharesAccountViewComponent` | `DELETE /accounts/share/${accountId}`<br>`GET /accounts/share/${accountId}` |
| `#/clients/:clientId/shares-accounts/:shareAccountId/actions/:name` | `SharesAccountActionsComponent` | `GET /accounts/share/${accountId}` |
| `#/clients/:clientId/shares-accounts/:shareAccountId/charges` | `ChargesTabComponent` | `DELETE /savingsaccounts/${accountId}/charges/${chargeId}` |
| `#/clients/:clientId/shares-accounts/:shareAccountId/dividends` | `DividendsTabComponent` | — |
| `#/clients/:clientId/shares-accounts/:shareAccountId/edit` | `EditSharesAccountComponent` | `GET /accounts/share/${accountId}` |
| `#/clients/:clientId/shares-accounts/:shareAccountId/general` | `GeneralTabComponent` | `GET /accounts/share/${accountId}` |
| `#/clients/:clientId/shares-accounts/:shareAccountId/transactions` | `TransactionsTabComponent` | — |
| `#/clients/:clientId/shares-accounts/create` | `CreateSharesAccountComponent` | `GET /accounts/share/template`<br>`POST /accounts/share` |

## system — Hệ thống

| Route | Component | API |
| :--- | :--- | :--- |
| `#/system` | `SystemComponent` | — |
| `#/system/account-number-preferences` | `AccountNumberPreferencesComponent` | `GET /accountnumberformats` |
| `#/system/account-number-preferences/:id` | `ViewAccountNumberPreferenceComponent` | `DELETE /accountnumberformats/${accountNumberPreferenceId}`<br>`GET /accountnumberformats/${accountNumberPreferenceId}` |
| `#/system/account-number-preferences/:id/edit` | `EditAccountNumberPreferenceComponent` | `GET /accountnumberformats/${accountNumberPreferenceId}`<br>`GET /accountnumberformats/template` |
| `#/system/account-number-preferences/create` | `CreateAccountNumberPreferenceComponent` | `GET /accountnumberformats/template`<br>`POST /accountnumberformats` |
| `#/system/audit-trails` | `AuditTrailsComponent` | `GET /audits/searchtemplate` |
| `#/system/audit-trails/:id` | `ViewAuditComponent` | `GET /audits/${auditTrailId}` |
| `#/system/codes` | `CodesComponent` | `GET /codes` |
| `#/system/codes/:id` | `ViewCodeComponent` | `DELETE /codes/${codeId}`<br>`DELETE /codes/${codeId}/codevalues/${codeValueId}`<br>`GET /codes/${codeId}`<br>`GET /codes/${codeId}/codevalues`<br>`POST /codes/${codeId}/codevalues` |
| `#/system/codes/:id/edit` | `EditCodeComponent` | `GET /codes/${codeId}`<br>`PUT /codes/${codeId}` |
| `#/system/codes/create` | `CreateCodeComponent` | `POST /codes` |
| `#/system/configurations` | `ConfigurationsComponent` | `GET /configurations` |
| `#/system/configurations/:id/edit` | `EditConfigurationComponent` | `GET /configurations/${configurationId}`<br>`PUT /configurations/${configurationId}` |
| `#/system/configure-mc-tasks` | `ConfigureMakerCheckerTasksComponent` | `GET /permissions`<br>`PUT /permissions` |
| `#/system/data-tables` | `ManageDataTablesComponent` | `GET /datatables` |
| `#/system/data-tables/:datatableName` | `ViewDataTableComponent` | `DELETE /datatables/${dataTableName}`<br>`GET /datatables/${dataTableName}` |
| `#/system/data-tables/:datatableName/edit` | `EditDataTableComponent` | `GET /codes`<br>`GET /datatables/${dataTableName}` |
| `#/system/data-tables/create` | `CreateDataTableComponent` | `GET /codes`<br>`POST /datatables` |
| `#/system/entity-to-entity-mapping` | `EntityToEntityMappingComponent` | `DELETE /entitytoentitymapping/${mapId}`<br>`GET /charges`<br>`GET /entitytoentitymapping`<br>`GET /entitytoentitymapping/${mapId}`<br>`GET /loanproducts`<br>`GET /offices`<br>`GET /roles`<br>`GET /savingsproducts`<br>`POST /entitytoentitymapping/${mapType}`<br>`PUT /entitytoentitymapping/${mapId}` |
| `#/system/external-events` | `ManageExternalEventsComponent` | `GET /externalevents/configuration`<br>`PUT /externalevents/configuration` |
| `#/system/external-services` | `ExternalServicesComponent` | — |
| `#/system/external-services/amazon-s3` | `AmazonS3Component` | `GET /externalservice/${externalConfigurationName}` |
| `#/system/external-services/amazon-s3/edit` | `EditAmazonS3Component` | `GET /externalservice/${externalConfigurationName}` |
| `#/system/external-services/email` | `EmailComponent` | `GET /externalservice/${externalConfigurationName}` |
| `#/system/external-services/email/edit` | `EditEmailComponent` | `GET /externalservice/${externalConfigurationName}` |
| `#/system/external-services/notification` | `NotificationComponent` | `GET /externalservice/${externalConfigurationName}` |
| `#/system/external-services/notification/edit` | `EditNotificationComponent` | `GET /externalservice/${externalConfigurationName}` |
| `#/system/external-services/sms` | `SMSComponent` | `GET /externalservice/${externalConfigurationName}` |
| `#/system/external-services/sms/edit` | `EditSMSComponent` | `GET /externalservice/${externalConfigurationName}` |
| `#/system/hooks` | `ManageHooksComponent` | `GET /hooks` |
| `#/system/hooks/:id` | `ViewHookComponent` | `DELETE /hooks/${hookId}`<br>`GET /hooks/${hookId}` |
| `#/system/hooks/:id/edit` | `EditHookComponent` | `GET /hooks/${hookId}`<br>`GET /hooks/template`<br>`PUT /hooks/${hookId}` |
| `#/system/hooks/create` | `CreateHookComponent` | `GET /hooks/template`<br>`POST /hooks` |
| `#/system/manage-jobs` | `ManageJobsComponent` | `GET /loans/is-catch-up-running` |
| `#/system/manage-jobs/:id` | `ViewSchedulerJobComponent` | `GET /jobs/${jobId}` |
| `#/system/manage-jobs/:id/edit` | `EditSchedulerJobComponent` | `GET /jobs/${jobId}`<br>`PUT /jobs/${jobId}` |
| `#/system/manage-jobs/:id/viewhistory` | `ViewHistorySchedulerJobComponent` | `GET /jobs/${jobId}/runhistory` |
| `#/system/reports` | `ManageReportsComponent` | `GET /reports` |
| `#/system/reports/:id` | `ViewReportComponent` | `DELETE /reports/${reportId}`<br>`GET /reports/${reportId}` |
| `#/system/reports/:id/edit` | `EditReportComponent` | `GET /reports/${reportId}`<br>`GET /reports/template`<br>`PUT /reports/${reportId}` |
| `#/system/reports/create` | `CreateReportComponent` | `GET /reports/template`<br>`POST /reports` |
| `#/system/roles-and-permissions` | `RolesAndPermissionsComponent` | `GET /roles` |
| `#/system/roles-and-permissions/:id` | `ViewRoleComponent` | `DELETE /roles/${roleId}`<br>`GET /roles/${roleId}/permissions`<br>`POST /roles/${roleId}`<br>`PUT /roles/${roleId}/permissions` |
| `#/system/roles-and-permissions/:id/edit` | `EditRoleComponent` | `GET /roles/${roleId}/permissions`<br>`PUT /roles/${roleId}` |
| `#/system/roles-and-permissions/add` | `AddRoleComponent` | — |
| `#/system/surveys` | `ManageSurveysComponent` | `GET /surveys`<br>`POST /surveys/${surveyId}` |
| `#/system/surveys/:id` | `ViewSurveyComponent` | `GET /surveys/${surveyId}` |
| `#/system/surveys/:id/edit` | `EditSurveyComponent` | `GET /surveys/${surveyId}` |
| `#/system/surveys/create` | `CreateSurveyComponent` | `POST /surveys` |

## tasks — Tác vụ

| Route | Component | API |
| :--- | :--- | :--- |
| `#/checker-inbox-and-tasks` | `CheckerInboxAndTasksComponent` | — |
| `#/checker-inbox-and-tasks/checker-inbox` | `CheckerInboxComponent` | `DELETE /makercheckers/${makerCheckerId}`<br>`GET /makercheckers`<br>`POST /makercheckers/${makerCheckerId}` |
| `#/checker-inbox-and-tasks/checker-inbox/:id/view` | `ViewCheckerInboxComponent` | `DELETE /makercheckers/${makerCheckerId}`<br>`GET /audits/${makerCheckerId}`<br>`POST /makercheckers/${makerCheckerId}` |
| `#/checker-inbox-and-tasks/client-approval` | `ClientApprovalComponent` | `POST /batches` |
| `#/checker-inbox-and-tasks/loan-approval` | `LoanApprovalComponent` | `GET /loans`<br>`POST /batches` |
| `#/checker-inbox-and-tasks/loan-disbursal` | `LoanDisbursalComponent` | `GET /loans`<br>`POST /batches` |
| `#/checker-inbox-and-tasks/reschedule-loan` | `RescheduleLoanComponent` | `POST /batches` |

## templates — Biểu mẫu

| Route | Component | API |
| :--- | :--- | :--- |
| `#/templates` | `TemplatesComponent` | `GET /templates` |
| `#/templates/:id` | `ViewTemplateComponent` | `DELETE /templates/${templateId}`<br>`GET /templates/${templateId}` |
| `#/templates/:id/edit` | `CreateEditComponent` | `GET /templates/${templateId}/template`<br>`POST /templates`<br>`PUT /templates/${templateId}` |
| `#/templates/create` | `CreateEditComponent` | `GET /templates/template`<br>`POST /templates`<br>`PUT /templates/${templateId}` |

## users — Người dùng

| Route | Component | API |
| :--- | :--- | :--- |
| `#/appusers` | `UsersComponent` | `GET /users` |
| `#/appusers/:id` | `ViewUserComponent` | `DELETE /users/${userId}`<br>`GET /users/${userId}`<br>`PUT /users/${userId}` |
| `#/appusers/:id/edit` | `EditUserComponent` | `GET /staff`<br>`GET /users/${userId}`<br>`GET /users/template`<br>`PUT /users/${userId}` |
| `#/appusers/create` | `CreateUserComponent` | `GET /staff`<br>`GET /users/template`<br>`POST /users` |
