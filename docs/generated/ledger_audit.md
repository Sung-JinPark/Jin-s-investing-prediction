# Ledger accumulation audit

- Generated: `2026-12-30T15:36:11+00:00`
- Latest completed NYSE day: `2026-12-29`
- Result: accumulating 91 · frozen 2 · stalled 2 · inactive 12 · violation 0 · planned 10

| Ledger | Cadence | Files / rows | Latest | Status | Finding |
|---|---:|---:|---:|---:|---|
| `forecast_records` | event | 92 | 2026-12-26 | **accumulating** | — |
| `forecast_evidence` | event | 56 | 2026-12-26 | **accumulating** | — |
| `ml_market_history` | weekly | 1 | 2026-12-26 | **accumulating** | — |
| `method_changes` | event | 1 | — | **accumulating** | — |
| `calibration_ledger` | event | 1 / 51 | 2026-11-09 | **accumulating** | — |
| `corrections_ledger` | event | 1 / 23 | — | **accumulating** | — |
| `benchmark_ledger` | event | 1 / 51 | — | **accumulating** | — |
| `cost_ledger` | event | 1 / 143 | — | **accumulating** | — |
| `provider_shadow_ledger` | event | 1 / 0 | — | **accumulating** | — |
| `scenario_archive` | trading_daily | 101 | 2026-12-29 | **stalled** | missing trading days: 2026-08-04, 2026-08-05, 2026-09-03, 2026-09-16, 2026-09-17, 2026-09-21, 2026-09-22, 2026-10-02, 2026-10-05, 2026-12-01, 2026-12-02, 2026-12-03, 2026-12-22 |
| `scenario_latest` | trading_daily | 1 | 2026-12-29 | **accumulating** | — |
| `cross_asset_archive` | trading_daily | 93 | 2026-12-29 | **stalled** | missing trading days: 2026-08-04, 2026-08-25, 2026-09-03, 2026-09-16, 2026-09-17, 2026-09-21, 2026-09-22, 2026-10-02, 2026-10-06, 2026-10-16, 2026-10-30, 2026-11-20, 2026-11-23, 2026-12-01, 2026-12-02, 2026-12-03, 2026-12-08, 2026-12-22; writer settles within 18h of the close; expects 2026-12-29 |
| `cross_asset_latest` | trading_daily | 1 | 2026-12-29 | **accumulating** | writer settles within 18h of the close; expects 2026-12-29 |
| `cross_asset_path_tracking` | trading_daily | 1 / 3 | — | **frozen** | — |
| `timeseries_daily6m_research_forecasts` | weekly | 1 | 2026-12-30 | **accumulating** | — |
| `timeseries_daily6m_research_resolutions` | trading_daily | 1 | 2026-12-30 | **accumulating** | — |
| `timeseries_daily6m_research_runs` | weekly | 48 | 2026-12-30 | **accumulating** | — |
| `timeseries_daily6m_v2_forecasts` | weekly | 1 | 2026-12-29 | **accumulating** | — |
| `timeseries_daily6m_v2_resolutions` | weekly | 1 | 2026-12-29 | **accumulating** | — |
| `timeseries_daily6m_v2_verdicts` | event | 0 | — | **planned** | — |
| `timeseries_daily6m_v2_runs` | weekly | 26 | 2026-12-29 | **accumulating** | — |
| `timeseries_daily6m_v2_approvals` | event | 1 | 2026-11-11 | **accumulating** | — |
| `timeseries_daily6m_v2_prereg` | event | 2 | — | **accumulating** | — |
| `timeseries_daily6m_v2_scorecard` | weekly | 1 | — | **accumulating** | — |
| `cross_asset_path_tracking_v2` | trading_daily | 1 / 258 | 2026-12-29 | **accumulating** | writer settles within 18h of the close; expects 2026-12-29 |
| `scenario_band_calibration` | trading_daily | 1 / 4095 | 2026-12-29 | **accumulating** | — |
| `market_event_calendar` | event | 1 / 171 | 2026-12-30 | **accumulating** | — |
| `signal_archive` | weekly | 24 | 2026-12-25 | **accumulating** | — |
| `liquidity_archive` | weekly | 22 | 2026-12-25 | **accumulating** | — |
| `rate_event_archive` | monthly | 88 | 2026-12-29 | **accumulating** | — |
| `realty_rate_sensitivity_archive` | monthly | 88 | 2026-12-29 | **accumulating** | — |
| `realty_dividends` | monthly | 1 / 347 | 2026-12-01 | **accumulating** | — |
| `realty_o_entry_cohort_archive` | monthly | 6 | 2026-12-01 | **accumulating** | — |
| `ai_capital_archives` | monthly | 12 | 2026-12-03 | **accumulating** | — |
| `dualdb_model_runs` | weekly | 0 | — | **inactive** | — |
| `source_monitoring` | trading_daily | 142 | 2026-12-30 | **accumulating** | missing trading days: 2026-08-25, 2026-08-27, 2026-08-28, 2026-10-23, 2026-11-04, 2026-12-02; writer settles within 18h of the close; expects 2026-12-29 |
| `source_monitoring_status` | trading_daily | 1 | 2026-12-30 | **accumulating** | writer settles within 18h of the close; expects 2026-12-29 |
| `ipo_reference_batch_receipts` | event | 17 | 2026-12-23 | **accumulating** | — |
| `ipo_reference_batch_status` | weekly | 1 | 2026-12-30 | **accumulating** | — |
| `ipo_edgar_candidates` | weekly | 1 | 2026-12-26 | **accumulating** | — |
| `ipo_ai_classification_decisions` | biweekly | 1 | 2026-12-19 | **accumulating** | — |
| `statistics_alert_notify_state` | event | 1 | 2026-12-09 | **accumulating** | — |
| `timeseries_raw_receipts` | trading_daily | 1 | — | **accumulating** | — |
| `timeseries_observation_facts` | trading_daily | 1 | — | **accumulating** | — |
| `timeseries_event_facts` | event | 0 | — | **inactive** | — |
| `timeseries_event_raw_receipts` | event | 0 | — | **inactive** | — |
| `timeseries_shadow_forecasts` | trading_daily | 1 | 2026-12-30 | **accumulating** | writer settles within 18h of the close; expects 2026-12-29 |
| `timeseries_shadow_resolutions` | trading_daily | 0 | — | **inactive** | — |
| `timeseries_shadow_corrections` | event | 0 | — | **inactive** | — |
| `timeseries_model_runs` | weekly | 19 | — | **accumulating** | — |
| `timeseries_backtest_runs` | monthly | 5 | — | **accumulating** | — |
| `raw_receipts` | event | 0 | — | **planned** | — |
| `quarantine` | event | 0 | — | **planned** | — |
| `bitemporal_facts` | event | 0 | — | **planned** | — |
| `forecast_timestamp_proof` | weekly | 1 | 2026-12-30 | **accumulating** | — |
| `research_pack` | monthly | 6 | — | **accumulating** | — |
| `scenario_v5_2_distinctness_shadow` | trading_daily | 1 | — | **accumulating** | — |
| `scenario_v5_2_sensitivity_grid` | event | 1 | — | **accumulating** | — |
| `timeseries_v8_sealed_evaluations` | event | 1 | — | **accumulating** | — |
| `timeseries_v8_shadow_forecasts` | weekly | 1 | 2026-12-24 | **accumulating** | — |
| `timeseries_v8_shadow_resolutions` | weekly | 1 | 2026-12-21 | **accumulating** | — |
| `timeseries_v8_holdout_scorings` | event | 1 | — | **accumulating** | — |
| `timeseries_v8_development_experiments` | event | 1 | — | **accumulating** | — |
| `timeseries_v15_shadow_forecasts` | weekly | 1 | 2026-12-29 | **accumulating** | — |
| `timeseries_v15_issuance_forecasts` | weekly | 1 | 2026-12-28 | **accumulating** | — |
| `timeseries_v15_shadow_resolutions` | weekly | 1 | 2026-12-29 | **accumulating** | — |
| `timeseries_v15_attempts` | event | 1 | 2026-12-15 | **accumulating** | — |
| `timeseries_v15_approvals` | event | 1 | 2026-11-11 | **accumulating** | — |
| `timeseries_v15_prereg` | event | 9 | 2026-11-06 | **accumulating** | — |
| `timeseries_v13_vol_experiments` | event | 1 | 2026-10-21 | **accumulating** | — |
| `timeseries_v13_holdout_scorings` | event | 1 | — | **accumulating** | — |
| `timeseries_v13_approvals` | event | 1 | 2026-11-11 | **accumulating** | — |
| `timeseries_v13_vol_live` | trading_daily | 1 | 2026-12-30 | **accumulating** | writer settles within 18h of the close; expects 2026-12-29 |
| `timeseries_v13_exog_vxn_observations` | event | 1 | 2014-12-31 | **accumulating** | — |
| `timeseries_v13_exog_raw_receipts` | event | 1 | 2026-10-21 | **accumulating** | — |
| `ml_reference_scores` | event | 1 | 2026-10-26 | **accumulating** | — |
| `ml_reference_approvals` | event | 1 | 2026-10-22 | **accumulating** | — |
| `timeseries_v13_exog_scheduled_events` | event | 1 | — | **accumulating** | — |
| `timeseries_v13_exog_cftc_tff` | event | 1 | — | **accumulating** | — |
| `timeseries_v13_exog_raw_blobs` | event | 15 | 2014-04-17 | **accumulating** | — |
| `timeseries_v13_prereg_diagnostics` | event | 9 | — | **accumulating** | — |
| `timeseries_v13_vol_live_resolutions` | trading_daily | 1 | 2026-12-29 | **accumulating** | writer settles within 18h of the close; expects 2026-12-29 |
| `timeseries_v13_live_verdict_applications` | event | 0 | — | **planned** | — |
| `timeseries_v13_vol_ladder_results` | event | 8 | — | **accumulating** | — |
| `timeseries_v13_vol_coefficients` | event | 1 | — | **frozen** | — |
| `trendlines_raw_artifacts` | event | 0 | — | **inactive** | — |
| `trendlines_raw_receipts` | event | 0 | — | **inactive** | — |
| `trendlines_bar_revisions` | event | 0 | — | **inactive** | — |
| `trendlines_snapshot_archive` | event | 18 | — | **accumulating** | — |
| `trendlines_snapshot_revisions` | event | 1 | — | **accumulating** | — |
| `trendlines_events` | event | 0 | — | **inactive** | — |
| `trendlines_latest` | manual | 1 | — | **accumulating** | — |
| `trendlines_rejected_raw` | event | 0 | — | **inactive** | — |
| `trendlines_rejection_receipts` | event | 0 | — | **inactive** | — |
| `trendlines_rejections` | event | 0 | — | **inactive** | — |
| `timeseries_v14_approvals` | event | 1 | 2026-10-22 | **accumulating** | — |
| `timeseries_v14_experiments` | event | 1 | 2026-10-23 | **accumulating** | — |
| `timeseries_v14_live` | trading_daily | 1 | — | **accumulating** | — |
| `timeseries_v14_live_resolutions` | trading_daily | 1 | — | **accumulating** | — |
| `timeseries_v14_prereg_diagnostics` | event | 1 | — | **accumulating** | — |
| `timeseries_v14_ladder_results` | event | 1 | — | **accumulating** | — |
| `timeseries_v15_vol_approvals` | event | 1 | 2026-11-11 | **accumulating** | — |
| `timeseries_v15_vol_arming` | event | 1 | 2026-11-11 | **accumulating** | — |
| `timeseries_v15_vol_shadow` | trading_daily | 1 | 2026-12-29 | **accumulating** | writer settles within 24h of the close; expects 2026-12-28 |
| `timeseries_v15_vol_shadow_resolutions` | trading_daily | 1 | 2026-12-28 | **accumulating** | writer settles within 24h of the close; expects 2026-12-28 |
| `timeseries_v15_vol_constants` | event | 1 | — | **accumulating** | — |
| `timeseries_v15_vol_prereg` | event | 1 | — | **accumulating** | — |
| `mts_research_events` | event | 0 | — | **planned** | — |
| `mts_research_forecasts` | event | 0 | — | **planned** | — |
| `mts_research_resolutions` | event | 0 | — | **planned** | — |
| `mts_research_attempts` | event | 0 | — | **planned** | — |
| `mts_research_approvals` | event | 0 | — | **planned** | — |
| `mts_research_exposures` | event | 1 | — | **accumulating** | — |
| `mts_research_v8_xnas_label_diagnostics` | event | 1 | — | **accumulating** | — |
| `mts_research_coherence_daily` | event | 1 | — | **accumulating** | — |
| `mts_research_v8_live_monitor` | event | 1 | — | **accumulating** | — |
| `mts_research_fed_ebp_v1` | event | 1 | — | **accumulating** | — |

## Interpretation

`frozen` is a deliberately retired ledger whose bytes remain immutable. `stalled` is an operational warning, not an immutable-record violation. A trading-daily ledger is held to the latest NYSE session closed (16:15 ET) by the audit time, or, when it registers `settle_hours`, to the session closed at least that many hours earlier, so a writer that runs the next morning is not read as stalled before it runs. `planned` means the layer is registered before first ingestion. Existing file hash changes and schema failures are `violation` and fail the check gate.
