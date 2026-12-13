# Test report

Generated 2026-12-13 from commit `e12825e`, on Windows 11 with Python 3.10,
Node 24 and PostgreSQL 16 in Docker. The output below is copied from the test runners;
only local paths and runner header lines were removed.

| Suite | Tests | Result | Line coverage |
|---|---|---|---|
| Backend (pytest, real PostgreSQL) | 225 | all passed | 97% |
| Frontend (Vitest + React Testing Library) | 51 | all passed | 96.2% |

The frontend tests mock the API modules. There is no automated browser end-to-end suite;
browser flows were checked by hand.

## Backend

```text
============================= test session starts =============================
collecting ... collected 225 items

tests/test_auth_login.py::TestLogin::test_returns_token_and_user PASSED  [  0%]
tests/test_auth_login.py::TestLogin::test_email_is_case_insensitive PASSED [  0%]
tests/test_auth_login.py::TestLogin::test_wrong_password_and_unknown_email_are_indistinguishable PASSED [  1%]
tests/test_auth_login.py::TestLogin::test_over_long_password_is_just_a_failed_login PASSED [  1%]
tests/test_auth_login.py::TestLogin::test_missing_credentials_are_rejected[body0] PASSED [  2%]
tests/test_auth_login.py::TestLogin::test_missing_credentials_are_rejected[body1] PASSED [  2%]
tests/test_auth_login.py::TestLogin::test_missing_credentials_are_rejected[body2] PASSED [  3%]
tests/test_auth_login.py::TestAuthentication::test_token_from_login_grants_access PASSED [  3%]
tests/test_auth_login.py::TestAuthentication::test_request_without_token_is_unauthorized PASSED [  4%]
tests/test_auth_login.py::TestAuthentication::test_invalid_tokens_are_rejected[garbage] PASSED [  4%]
tests/test_auth_login.py::TestAuthentication::test_invalid_tokens_are_rejected[wrong-signature] PASSED [  4%]
tests/test_auth_login.py::TestAuthentication::test_invalid_tokens_are_rejected[expired] PASSED [  5%]
tests/test_auth_login.py::TestAuthentication::test_invalid_tokens_are_rejected[bad-subject] PASSED [  5%]
tests/test_auth_login.py::TestAuthentication::test_invalid_tokens_are_rejected[unknown-user] PASSED [  6%]
tests/test_auth_login.py::TestAuthentication::test_invalid_tokens_are_rejected[no-expiry] PASSED [  6%]
tests/test_auth_login.py::TestAuthentication::test_invalid_tokens_are_rejected[alg-none] PASSED [  7%]
tests/test_auth_login.py::TestAdminGuard::test_admin_is_allowed PASSED   [  7%]
tests/test_auth_login.py::TestAdminGuard::test_customer_is_forbidden PASSED [  8%]
tests/test_auth_login.py::TestAdminGuard::test_role_comes_from_the_database_not_the_token PASSED [  8%]
tests/test_auth_login.py::TestAdminGuard::test_anonymous_is_unauthorized PASSED [  8%]
tests/test_auth_register.py::test_registers_a_customer_and_returns_public_fields PASSED [  9%]
tests/test_auth_register.py::test_password_is_stored_hashed PASSED       [  9%]
tests/test_auth_register.py::test_cannot_self_register_as_admin PASSED   [ 10%]
tests/test_auth_register.py::test_email_and_name_are_normalised PASSED   [ 10%]
tests/test_auth_register.py::test_duplicate_email_is_rejected[alice@example.com] PASSED [ 11%]
tests/test_auth_register.py::test_duplicate_email_is_rejected[ALICE@example.com] PASSED [ 11%]
tests/test_auth_register.py::test_invalid_input_is_rejected[overrides0] PASSED [ 12%]
tests/test_auth_register.py::test_invalid_input_is_rejected[overrides1] PASSED [ 12%]
tests/test_auth_register.py::test_invalid_input_is_rejected[overrides2] PASSED [ 12%]
tests/test_auth_register.py::test_invalid_input_is_rejected[overrides3] PASSED [ 13%]
tests/test_auth_register.py::test_invalid_input_is_rejected[overrides4] PASSED [ 13%]
tests/test_auth_register.py::test_invalid_input_is_rejected[overrides5] PASSED [ 14%]
tests/test_auth_register.py::test_invalid_input_is_rejected[overrides6] PASSED [ 14%]
tests/test_auth_register.py::test_invalid_input_is_rejected[overrides7] PASSED [ 15%]
tests/test_auth_register.py::test_missing_field_is_rejected_with_a_readable_message[name] PASSED [ 15%]
tests/test_auth_register.py::test_missing_field_is_rejected_with_a_readable_message[email] PASSED [ 16%]
tests/test_auth_register.py::test_missing_field_is_rejected_with_a_readable_message[password] PASSED [ 16%]
tests/test_auth_register.py::test_validation_errors_do_not_echo_the_password PASSED [ 16%]
tests/test_bookings.py::TestBookTickets::test_successful_booking_is_recorded_and_takes_seats PASSED [ 17%]
tests/test_bookings.py::TestBookTickets::test_can_book_the_last_seats PASSED [ 17%]
tests/test_bookings.py::TestBookTickets::test_later_price_changes_do_not_alter_the_total PASSED [ 18%]
tests/test_bookings.py::TestBookTickets::test_very_large_totals_are_stored PASSED [ 18%]
tests/test_bookings.py::TestBookTickets::test_ticket_count_must_be_a_whole_number_of_at_least_one[0] PASSED [ 19%]
tests/test_bookings.py::TestBookTickets::test_ticket_count_must_be_a_whole_number_of_at_least_one[-1] PASSED [ 19%]
tests/test_bookings.py::TestBookTickets::test_ticket_count_must_be_a_whole_number_of_at_least_one[1.5] PASSED [ 20%]
tests/test_bookings.py::TestBookTickets::test_ticket_count_must_be_a_whole_number_of_at_least_one[2.0] PASSED [ 20%]
tests/test_bookings.py::TestBookTickets::test_ticket_count_must_be_a_whole_number_of_at_least_one[2] PASSED [ 20%]
tests/test_bookings.py::TestBookTickets::test_ticket_count_must_be_a_whole_number_of_at_least_one[True] PASSED [ 21%]
tests/test_bookings.py::TestBookTickets::test_ticket_count_must_be_a_whole_number_of_at_least_one[None] PASSED [ 21%]
tests/test_bookings.py::TestBookTickets::test_cannot_book_more_than_available[3-4] PASSED [ 22%]
tests/test_bookings.py::TestBookTickets::test_cannot_book_more_than_available[0-1] PASSED [ 22%]
tests/test_bookings.py::TestBookTickets::test_cannot_book_an_event_that_has_started PASSED [ 23%]
tests/test_bookings.py::TestBookTickets::test_unknown_event_is_404 PASSED [ 23%]
tests/test_bookings.py::TestBookTickets::test_requires_login PASSED      [ 24%]
tests/test_bookings.py::TestConcurrentBooking::test_simultaneous_requests_never_oversell[1-5] PASSED [ 24%]
tests/test_bookings.py::TestConcurrentBooking::test_simultaneous_requests_never_oversell[2-2] PASSED [ 24%]
tests/test_bookings.py::TestMyBookings::test_lists_only_my_bookings_newest_first PASSED [ 25%]
tests/test_bookings.py::TestMyBookings::test_is_empty_for_a_new_user PASSED [ 25%]
tests/test_bookings.py::TestMyBookings::test_requires_login PASSED       [ 26%]
tests/test_cancellation.py::TestCancel::test_owner_cancels_and_seats_are_restored PASSED [ 26%]
tests/test_cancellation.py::TestCancel::test_record_is_kept_in_history PASSED [ 27%]
tests/test_cancellation.py::TestCancel::test_cannot_cancel_twice PASSED  [ 27%]
tests/test_cancellation.py::TestCancel::test_nobody_else_can_cancel[customer] PASSED [ 28%]
tests/test_cancellation.py::TestCancel::test_nobody_else_can_cancel[admin] PASSED [ 28%]
tests/test_cancellation.py::TestCancel::test_cannot_cancel_after_the_event_starts PASSED [ 28%]
tests/test_cancellation.py::TestCancel::test_history_marks_started_events_as_not_cancellable PASSED [ 29%]
tests/test_cancellation.py::TestCancel::test_unknown_booking_is_404 PASSED [ 29%]
tests/test_cancellation.py::TestCancel::test_requires_login PASSED       [ 30%]
tests/test_cancellation.py::TestCancel::test_simultaneous_cancellations_restore_seats_once PASSED [ 30%]
tests/test_cancellation.py::TestCancel::test_freed_seats_can_be_booked_again PASSED [ 31%]
tests/test_config.py::test_database_url_always_selects_the_installed_driver[postgresql://user:secret@db.example.com:5432/app] PASSED [ 31%]
tests/test_config.py::test_database_url_always_selects_the_installed_driver[postgres://user:secret@db.example.com:5432/app] PASSED [ 32%]
tests/test_config.py::test_database_url_always_selects_the_installed_driver[postgresql+psycopg://user:secret@db.example.com:5432/app] PASSED [ 32%]
tests/test_database_connection.py::test_settings_read_values_from_environment PASSED [ 32%]
tests/test_database_connection.py::test_engine_connects_to_postgresql PASSED [ 33%]
tests/test_edge_cases.py::test_out_of_range_ids_are_rejected[get-/api/events/{id}-None-0] PASSED [ 33%]
tests/test_edge_cases.py::test_out_of_range_ids_are_rejected[get-/api/events/{id}-None--1] PASSED [ 34%]
tests/test_edge_cases.py::test_out_of_range_ids_are_rejected[get-/api/events/{id}-None-3000000000] PASSED [ 34%]
tests/test_edge_cases.py::test_out_of_range_ids_are_rejected[get-/api/events/{id}-None-99999999999999999999] PASSED [ 35%]
tests/test_edge_cases.py::test_out_of_range_ids_are_rejected[put-/api/events/{id}-body1-0] PASSED [ 35%]
tests/test_edge_cases.py::test_out_of_range_ids_are_rejected[put-/api/events/{id}-body1--1] PASSED [ 36%]
tests/test_edge_cases.py::test_out_of_range_ids_are_rejected[put-/api/events/{id}-body1-3000000000] PASSED [ 36%]
tests/test_edge_cases.py::test_out_of_range_ids_are_rejected[put-/api/events/{id}-body1-99999999999999999999] PASSED [ 36%]
tests/test_edge_cases.py::test_out_of_range_ids_are_rejected[delete-/api/events/{id}-None-0] PASSED [ 37%]
tests/test_edge_cases.py::test_out_of_range_ids_are_rejected[delete-/api/events/{id}-None--1] PASSED [ 37%]
tests/test_edge_cases.py::test_out_of_range_ids_are_rejected[delete-/api/events/{id}-None-3000000000] PASSED [ 38%]
tests/test_edge_cases.py::test_out_of_range_ids_are_rejected[delete-/api/events/{id}-None-99999999999999999999] PASSED [ 38%]
tests/test_edge_cases.py::test_out_of_range_ids_are_rejected[post-/api/events/{id}/add-seats-body3-0] PASSED [ 39%]
tests/test_edge_cases.py::test_out_of_range_ids_are_rejected[post-/api/events/{id}/add-seats-body3--1] PASSED [ 39%]
tests/test_edge_cases.py::test_out_of_range_ids_are_rejected[post-/api/events/{id}/add-seats-body3-3000000000] PASSED [ 40%]
tests/test_edge_cases.py::test_out_of_range_ids_are_rejected[post-/api/events/{id}/add-seats-body3-99999999999999999999] PASSED [ 40%]
tests/test_edge_cases.py::test_out_of_range_ids_are_rejected[post-/api/events/{id}/book-body4-0] PASSED [ 40%]
tests/test_edge_cases.py::test_out_of_range_ids_are_rejected[post-/api/events/{id}/book-body4--1] PASSED [ 41%]
tests/test_edge_cases.py::test_out_of_range_ids_are_rejected[post-/api/events/{id}/book-body4-3000000000] PASSED [ 41%]
tests/test_edge_cases.py::test_out_of_range_ids_are_rejected[post-/api/events/{id}/book-body4-99999999999999999999] PASSED [ 42%]
tests/test_edge_cases.py::test_out_of_range_ids_are_rejected[post-/api/bookings/{id}/cancel-None-0] PASSED [ 42%]
tests/test_edge_cases.py::test_out_of_range_ids_are_rejected[post-/api/bookings/{id}/cancel-None--1] PASSED [ 43%]
tests/test_edge_cases.py::test_out_of_range_ids_are_rejected[post-/api/bookings/{id}/cancel-None-3000000000] PASSED [ 43%]
tests/test_edge_cases.py::test_out_of_range_ids_are_rejected[post-/api/bookings/{id}/cancel-None-99999999999999999999] PASSED [ 44%]
tests/test_edge_cases.py::test_huge_offset_is_rejected[/api/events?offset=99999999999999999999] PASSED [ 44%]
tests/test_edge_cases.py::test_huge_offset_is_rejected[/api/events/search?offset=99999999999999999999] PASSED [ 44%]
tests/test_edge_cases.py::test_nul_character_in_search_is_rejected[q=%00] PASSED [ 45%]
tests/test_edge_cases.py::test_nul_character_in_search_is_rejected[venue=a%00] PASSED [ 45%]
tests/test_edge_cases.py::test_nul_character_in_an_event_is_rejected[event_code] PASSED [ 46%]
tests/test_edge_cases.py::test_nul_character_in_an_event_is_rejected[name] PASSED [ 46%]
tests/test_edge_cases.py::test_nul_character_in_an_event_is_rejected[venue] PASSED [ 47%]
tests/test_edge_cases.py::test_nul_character_in_auth_is_rejected[/api/auth/register-body0] PASSED [ 47%]
tests/test_edge_cases.py::test_nul_character_in_auth_is_rejected[/api/auth/login-body1] PASSED [ 48%]
tests/test_edge_cases.py::test_absurd_event_dates_are_rejected[0001-01-01T00:00:00+14:00] PASSED [ 48%]
tests/test_edge_cases.py::test_absurd_event_dates_are_rejected[1969-12-31T23:59:59Z] PASSED [ 48%]
tests/test_edge_cases.py::test_absurd_event_dates_are_rejected[9999-12-31T23:59:59-12:00] PASSED [ 49%]
tests/test_events_manage.py::TestAccessControl::test_customers_cannot_use_admin_operations[post-/api/events-body0] PASSED [ 49%]
tests/test_events_manage.py::TestAccessControl::test_customers_cannot_use_admin_operations[put-/api/events/1-body1] PASSED [ 50%]
tests/test_events_manage.py::TestAccessControl::test_customers_cannot_use_admin_operations[delete-/api/events/1-None] PASSED [ 50%]
tests/test_events_manage.py::TestAccessControl::test_customers_cannot_use_admin_operations[post-/api/events/1/add-seats-body3] PASSED [ 51%]
tests/test_events_manage.py::TestAccessControl::test_anonymous_requests_are_unauthorized[post-/api/events-body0] PASSED [ 51%]
tests/test_events_manage.py::TestAccessControl::test_anonymous_requests_are_unauthorized[put-/api/events/1-body1] PASSED [ 52%]
tests/test_events_manage.py::TestAccessControl::test_anonymous_requests_are_unauthorized[delete-/api/events/1-None] PASSED [ 52%]
tests/test_events_manage.py::TestAccessControl::test_anonymous_requests_are_unauthorized[post-/api/events/1/add-seats-body3] PASSED [ 52%]
tests/test_events_manage.py::TestAccessControl::test_anonymous_requests_are_unauthorized[get-/api/events-None] PASSED [ 53%]
tests/test_events_manage.py::TestAccessControl::test_anonymous_requests_are_unauthorized[get-/api/events/1-None] PASSED [ 53%]
tests/test_events_manage.py::TestCreate::test_admin_creates_an_event PASSED [ 54%]
tests/test_events_manage.py::TestCreate::test_duplicate_event_code_is_rejected[rock-001] PASSED [ 54%]
tests/test_events_manage.py::TestCreate::test_duplicate_event_code_is_rejected[ROCK-001] PASSED [ 55%]
tests/test_events_manage.py::TestCreate::test_duplicate_event_code_is_rejected[  Rock-001 ] PASSED [ 55%]
tests/test_events_manage.py::TestCreate::test_invalid_event_is_rejected[overrides0] PASSED [ 56%]
tests/test_events_manage.py::TestCreate::test_invalid_event_is_rejected[overrides1] PASSED [ 56%]
tests/test_events_manage.py::TestCreate::test_invalid_event_is_rejected[overrides2] PASSED [ 56%]
tests/test_events_manage.py::TestCreate::test_invalid_event_is_rejected[overrides3] PASSED [ 57%]
tests/test_events_manage.py::TestCreate::test_invalid_event_is_rejected[overrides4] PASSED [ 57%]
tests/test_events_manage.py::TestCreate::test_invalid_event_is_rejected[overrides5] PASSED [ 58%]
tests/test_events_manage.py::TestCreate::test_invalid_event_is_rejected[overrides6] PASSED [ 58%]
tests/test_events_manage.py::TestCreate::test_invalid_event_is_rejected[overrides7] PASSED [ 59%]
tests/test_events_manage.py::TestCreate::test_invalid_event_is_rejected[overrides8] PASSED [ 59%]
tests/test_events_manage.py::TestCreate::test_invalid_event_is_rejected[overrides9] PASSED [ 60%]
tests/test_events_manage.py::TestCreate::test_invalid_event_is_rejected[overrides10] PASSED [ 60%]
tests/test_events_manage.py::TestCreate::test_invalid_event_is_rejected[overrides11] PASSED [ 60%]
tests/test_events_manage.py::TestCreate::test_invalid_event_is_rejected[overrides12] PASSED [ 61%]
tests/test_events_manage.py::TestCreate::test_invalid_event_is_rejected[overrides13] PASSED [ 61%]
tests/test_events_manage.py::TestListAndRead::test_lists_only_upcoming_events_soonest_first PASSED [ 62%]
tests/test_events_manage.py::TestListAndRead::test_paginates PASSED      [ 62%]
tests/test_events_manage.py::TestListAndRead::test_rejects_bad_pagination[limit=0] PASSED [ 63%]
tests/test_events_manage.py::TestListAndRead::test_rejects_bad_pagination[limit=201] PASSED [ 63%]
tests/test_events_manage.py::TestListAndRead::test_rejects_bad_pagination[offset=-1] PASSED [ 64%]
tests/test_events_manage.py::TestListAndRead::test_reads_one_event PASSED [ 64%]
tests/test_events_manage.py::TestListAndRead::test_unknown_event_is_404 PASSED [ 64%]
tests/test_events_manage.py::TestUpdate::test_admin_updates_details PASSED [ 65%]
tests/test_events_manage.py::TestUpdate::test_omitting_seats_leaves_them_unchanged PASSED [ 65%]
tests/test_events_manage.py::TestUpdate::test_keeping_its_own_code_is_allowed PASSED [ 66%]
tests/test_events_manage.py::TestUpdate::test_taking_another_events_code_is_rejected PASSED [ 66%]
tests/test_events_manage.py::TestUpdate::test_unknown_event_is_404 PASSED [ 67%]
tests/test_events_manage.py::TestDelete::test_admin_deletes_an_event PASSED [ 67%]
tests/test_events_manage.py::TestDelete::test_refuses_while_confirmed_bookings_exist PASSED [ 68%]
tests/test_events_manage.py::TestDelete::test_removes_cancelled_bookings_with_the_event PASSED [ 68%]
tests/test_events_manage.py::TestDelete::test_unknown_event_is_404 PASSED [ 68%]
tests/test_events_manage.py::TestAddSeats::test_admin_adds_seats PASSED  [ 69%]
tests/test_events_manage.py::TestAddSeats::test_invalid_amounts_are_rejected[0] PASSED [ 69%]
tests/test_events_manage.py::TestAddSeats::test_invalid_amounts_are_rejected[-5] PASSED [ 70%]
tests/test_events_manage.py::TestAddSeats::test_invalid_amounts_are_rejected[1.5] PASSED [ 70%]
tests/test_events_manage.py::TestAddSeats::test_invalid_amounts_are_rejected[10] PASSED [ 71%]
tests/test_events_manage.py::TestAddSeats::test_invalid_amounts_are_rejected[None] PASSED [ 71%]
tests/test_events_manage.py::TestAddSeats::test_invalid_amounts_are_rejected[1000001] PASSED [ 72%]
tests/test_events_manage.py::TestAddSeats::test_total_cannot_exceed_the_maximum PASSED [ 72%]
tests/test_events_manage.py::TestAddSeats::test_concurrent_additions_are_not_lost PASSED [ 72%]
tests/test_events_manage.py::TestAddSeats::test_unknown_event_is_404 PASSED [ 73%]
tests/test_events_search.py::test_without_filters_returns_all_upcoming_events PASSED [ 73%]
tests/test_events_search.py::test_blank_filters_are_ignored PASSED       [ 74%]
tests/test_events_search.py::test_filters[params0-expected0] PASSED      [ 74%]
tests/test_events_search.py::test_filters[params1-expected1] PASSED      [ 75%]
tests/test_events_search.py::test_filters[params2-expected2] PASSED      [ 75%]
tests/test_events_search.py::test_filters[params3-expected3] PASSED      [ 76%]
tests/test_events_search.py::test_filters[params4-expected4] PASSED      [ 76%]
tests/test_events_search.py::test_filters[params5-expected5] PASSED      [ 76%]
tests/test_events_search.py::test_filters[params6-expected6] PASSED      [ 77%]
tests/test_events_search.py::test_filters[params7-expected7] PASSED      [ 77%]
tests/test_events_search.py::test_filters[params8-expected8] PASSED      [ 78%]
tests/test_events_search.py::test_filters[params9-expected9] PASSED      [ 78%]
tests/test_events_search.py::test_filters[params10-expected10] PASSED    [ 79%]
tests/test_events_search.py::test_filters[params11-expected11] PASSED    [ 79%]
tests/test_events_search.py::test_filters[params12-expected12] PASSED    [ 80%]
tests/test_events_search.py::test_filters[params13-expected13] PASSED    [ 80%]
tests/test_events_search.py::test_filters[params14-expected14] PASSED    [ 80%]
tests/test_events_search.py::test_results_are_paginated_with_a_total PASSED [ 81%]
tests/test_events_search.py::test_invalid_filters_are_rejected[category=opera] PASSED [ 81%]
tests/test_events_search.py::test_invalid_filters_are_rejected[min_price=-1] PASSED [ 82%]
tests/test_events_search.py::test_invalid_filters_are_rejected[max_price=abc] PASSED [ 82%]
tests/test_events_search.py::test_invalid_filters_are_rejected[min_price=50&max_price=10] PASSED [ 83%]
tests/test_events_search.py::test_invalid_filters_are_rejected[date_from=31-12-2031] PASSED [ 83%]
tests/test_events_search.py::test_invalid_filters_are_rejected[date_from=2031-01-01T10:00:00] PASSED [ 84%]
tests/test_events_search.py::test_invalid_filters_are_rejected[date_from=2031-05-01&date_to=2031-04-01] PASSED [ 84%]
tests/test_events_search.py::test_search_requires_login PASSED           [ 84%]
tests/test_frontend_hosting.py::test_app_routes_serve_the_page_so_reload_works[/] PASSED [ 85%]
tests/test_frontend_hosting.py::test_app_routes_serve_the_page_so_reload_works[/bookings] PASSED [ 85%]
tests/test_frontend_hosting.py::test_app_routes_serve_the_page_so_reload_works[/events/3] PASSED [ 86%]
tests/test_frontend_hosting.py::test_built_files_are_served PASSED       [ 86%]
tests/test_frontend_hosting.py::test_missing_built_file_is_not_answered_with_the_page PASSED [ 87%]
tests/test_frontend_hosting.py::test_api_still_answers_and_unknown_api_paths_stay_json_404 PASSED [ 87%]
tests/test_frontend_hosting.py::test_files_outside_the_build_are_never_served[/..%2Fsecret.txt] PASSED [ 88%]
tests/test_frontend_hosting.py::test_files_outside_the_build_are_never_served[/%2E%2E/secret.txt] PASSED [ 88%]
tests/test_frontend_hosting.py::test_files_outside_the_build_are_never_served[/assets/..%2F..%2Fsecret.txt] PASSED [ 88%]
tests/test_frontend_hosting.py::test_without_static_dir_only_the_api_is_served PASSED [ 89%]
tests/test_journey.py::test_register_search_book_and_cancel PASSED       [ 89%]
tests/test_migrations.py::test_migrations_upgrade_match_models_and_downgrade_cleanly PASSED [ 90%]
tests/test_models.py::TestUser::test_defaults_to_customer_role_and_sets_created_at PASSED [ 90%]
tests/test_models.py::TestUser::test_can_be_created_as_admin PASSED      [ 91%]
tests/test_models.py::TestUser::test_email_is_unique PASSED              [ 91%]
tests/test_models.py::TestUser::test_email_uniqueness_ignores_case PASSED [ 92%]
tests/test_models.py::TestEvent::test_persists_all_required_fields PASSED [ 92%]
tests/test_models.py::TestEvent::test_event_code_is_normalised_to_upper_case PASSED [ 92%]
tests/test_models.py::TestEvent::test_event_code_is_unique PASSED        [ 93%]
tests/test_models.py::TestEvent::test_event_code_uniqueness_ignores_case PASSED [ 93%]
tests/test_models.py::TestEvent::test_seats_available_cannot_be_negative PASSED [ 94%]
tests/test_models.py::TestEvent::test_ticket_price_cannot_be_negative PASSED [ 94%]
tests/test_models.py::TestEvent::test_zero_seats_is_allowed_for_sold_out_events PASSED [ 95%]
tests/test_models.py::TestBooking::test_defaults_to_confirmed_and_records_booking_time PASSED [ 95%]
tests/test_models.py::TestBooking::test_links_user_and_event_both_ways PASSED [ 96%]
tests/test_models.py::TestBooking::test_tickets_must_be_at_least_one[0] PASSED [ 96%]
tests/test_models.py::TestBooking::test_tickets_must_be_at_least_one[-3] PASSED [ 96%]
tests/test_models.py::TestBooking::test_booking_requires_existing_user_and_event PASSED [ 97%]
tests/test_models.py::TestBooking::test_event_with_bookings_cannot_be_deleted_directly PASSED [ 97%]
tests/test_seed.py::test_creates_an_admin_with_a_hashed_password PASSED  [ 98%]
tests/test_seed.py::test_running_twice_does_not_duplicate_or_change_the_account PASSED [ 98%]
tests/test_seed.py::test_refuses_to_promote_an_existing_customer PASSED  [ 99%]
tests/test_seed.py::test_rejects_a_weak_password PASSED                  [ 99%]
tests/test_seed.py::test_demo_events_are_upcoming_varied_and_not_duplicated PASSED [100%]

=============================== tests coverage ================================
_______________ coverage: platform win32, python 3.10.0-final-0 _______________

Name                                     Stmts   Miss  Cover
------------------------------------------------------------
app\__init__.py                              0      0   100%
app\config.py                               23      0   100%
app\core\__init__.py                         0      0   100%
app\core\deps.py                            20      0   100%
app\core\exceptions.py                      80      0   100%
app\core\security.py                        22      0   100%
app\database.py                             18      7    61%
app\main.py                                 21      0   100%
app\models\__init__.py                       4      0   100%
app\models\_types.py                         4      0   100%
app\models\booking.py                       27      0   100%
app\models\event.py                         45      0   100%
app\models\user.py                          20      0   100%
app\repositories\__init__.py                 0      0   100%
app\repositories\booking_repository.py      14      0   100%
app\repositories\event_repository.py        49      0   100%
app\repositories\user_repository.py         14      0   100%
app\routers\__init__.py                      0      0   100%
app\routers\auth.py                         21      0   100%
app\routers\bookings.py                     20      0   100%
app\routers\events.py                       34      0   100%
app\routers\params.py                        4      0   100%
app\schemas\__init__.py                      0      0   100%
app\schemas\auth.py                         26      0   100%
app\schemas\booking.py                      18      0   100%
app\schemas\event.py                        45      0   100%
app\schemas\search.py                       38      0   100%
app\services\__init__.py                     0      0   100%
app\services\auth_service.py                26      2    92%
app\services\booking_service.py             42      1    98%
app\services\event_service.py               60      2    97%
app\web.py                                  15      0   100%
scripts\__init__.py                          0      0   100%
scripts\seed.py                             49     10    80%
------------------------------------------------------------
TOTAL                                      759     22    97%
============================ 225 passed in 52.81s =============================
```

## Frontend

```text
RUN  v5.1.2 <repo>/frontend

 ✓ src/tests/client.test.ts > api client > sends the stored token as a bearer header 5ms
 ✓ src/tests/client.test.ts > api client > reports an expired session when an authenticated request gets 401 5ms
 ✓ src/tests/client.test.ts > api client > does not treat a failed login as an expired session 3ms
 ✓ src/tests/client.test.ts > api client > prefers the API error message and falls back to a readable one 1ms
 ✓ src/tests/resilience.test.tsx > when the server cannot be reached > says so instead of a generic message 4ms
 ✓ src/tests/auth.test.tsx > protected routes > sends anonymous visitors to the login page 172ms
 ✓ src/tests/auth.test.tsx > protected routes > keeps customers out of the admin area 67ms
 ✓ src/tests/events.test.tsx > event dashboard > lists upcoming events with venue, price and seats left 214ms
 ✓ src/tests/events.test.tsx > event dashboard > shows an empty state 51ms
 ✓ src/tests/resilience.test.tsx > when the server cannot be reached > keeps the session and lets the user retry 258ms
 ✓ src/tests/resilience.test.tsx > when the server cannot be reached > still logs out when the stored session is rejected 37ms
 ✓ src/tests/events.test.tsx > event dashboard > shows the error when loading fails 47ms
 ✓ src/tests/events.test.tsx > event dashboard > sets the book button correctly when the event is available 61ms
 ✓ src/tests/events.test.tsx > event dashboard > sets the book button correctly when the event is sold out 45ms
 ✓ src/tests/events.test.tsx > event dashboard > sets the book button correctly when the event has started 46ms
 ✓ src/tests/resilience.test.tsx > when data changes underneath the user > updates the seat limit in the open booking dialog 179ms
 ✓ src/tests/booking.test.tsx > booking tickets > books the chosen number of tickets and confirms 496ms
 ✓ src/tests/events.test.tsx > event dashboard > pages through results 107ms
 ✓ src/tests/resilience.test.tsx > when data changes underneath the user > says the event is sold out if the last seats went 141ms
 ✓ src/tests/booking.test.tsx > booking tickets > does not allow a quantity of "0" 139ms
 ✓ src/tests/auth.test.tsx > login > logs in, stores the token and opens the events page 488ms
 ✓ src/tests/resilience.test.tsx > when data changes underneath the user > refreshes My Bookings when a cancellation is refused 122ms
 ✓ src/tests/booking.test.tsx > booking tickets > does not allow a quantity of "1.5" 200ms
 ✓ src/tests/resilience.test.tsx > when data changes underneath the user > returns to the previous page when the last event on a page is deleted 217ms
 ✓ src/tests/resilience.test.tsx > when data changes underneath the user > sends an expired session back to the login page 24ms
 ✓ src/tests/resilience.test.tsx > bad links > shows "not found" for a non-numeric event id without calling the API 24ms
 ✓ src/tests/booking.test.tsx > booking tickets > does not allow a quantity of "21" 203ms
 ✓ src/tests/booking.test.tsx > booking tickets > does not allow a quantity of "" 123ms
 ✓ src/tests/auth.test.tsx > login > shows the server message when the credentials are wrong 526ms
 ✓ src/tests/auth.test.tsx > login > logs out and forgets the token 63ms
 ✓ src/tests/booking.test.tsx > booking tickets > shows why a booking failed and keeps the dialog open 120ms
 ✓ src/tests/admin.test.tsx > admin dashboard > adds an event 1280ms
 ✓ src/tests/booking.test.tsx > booking tickets > closes with the Escape key 125ms
 ✓ src/tests/booking.test.tsx > my bookings > lists bookings and offers cancel only when allowed 17ms
 ✓ src/tests/booking.test.tsx > my bookings > cancels after confirmation 101ms
 ✓ src/tests/booking.test.tsx > my bookings > shows the reason when cancelling fails 143ms
 ✓ src/tests/booking.test.tsx > my bookings > has an empty state 14ms
 ✓ src/tests/events.test.tsx > search and filters > searches by name, venue, category, dates and price 1190ms
 ✓ src/tests/events.test.tsx > search and filters > applies the category from a landing page link 14ms
 ✓ src/tests/auth.test.tsx > registration > rejects a short password without calling the API 601ms
 ✓ src/tests/events.test.tsx > search and filters > returns to all events when filters are cleared 388ms
 ✓ src/tests/events.test.tsx > event details > shows one event 30ms
 ✓ src/tests/events.test.tsx > event details > explains when the event does not exist 15ms
 ✓ src/tests/events.test.tsx > filters on small screens > can be expanded and collapsed 65ms
 ✓ src/tests/admin.test.tsx > admin dashboard > shows the duplicate code error and keeps the form open 1128ms
 ✓ src/tests/auth.test.tsx > registration > creates the account and logs straight in 612ms
 ✓ src/tests/admin.test.tsx > admin dashboard > asks for every field before submitting 122ms
 ✓ src/tests/admin.test.tsx > admin dashboard > updates details without touching the seat count 403ms
 ✓ src/tests/admin.test.tsx > admin dashboard > adds seats 209ms
 ✓ src/tests/admin.test.tsx > admin dashboard > deletes an event after confirmation 111ms
 ✓ src/tests/admin.test.tsx > admin dashboard > explains why an event cannot be deleted 167ms

 Test Files  6 passed (6)
      Tests  51 passed (51)
   Start at  11:23:46
   Duration  6.46s (tests 40%, environment 36%, import 12%, setup 10%, transform 2%)

stderr | src/tests/resilience.test.tsx > when data changes underneath the user > sends an expired session back to the login page
An update to AuthProvider inside a test was not wrapped in act(...).

When testing, code that causes React state updates should be wrapped into act(...):

act(() => {
  /* fire events that update state */
});
/* assert on the output */

This ensures that you're testing the behavior the user would see in the browser. Learn more at https://react.dev/link/wrap-tests-with-act
An update to AuthProvider inside a test was not wrapped in act(...).

When testing, code that causes React state updates should be wrapped into act(...):

act(() => {
  /* fire events that update state */
});
/* assert on the output */

This ensures that you're testing the behavior the user would see in the browser. Learn more at https://react.dev/link/wrap-tests-with-act
```

## Frontend coverage

```text
Coverage report from v8
-------------------|---------|----------|---------|---------|-------------------
File               | % Stmts | % Branch | % Funcs | % Lines | Uncovered Line #s 
-------------------|---------|----------|---------|---------|-------------------
All files          |   92.01 |    90.12 |   84.61 |    96.2 |                   
 src               |      50 |      100 |     100 |      50 |                   
  main.tsx         |       0 |      100 |     100 |       0 | 7                 
 src/api           |   72.34 |    94.11 |   33.33 |   91.17 |                   
  auth.ts          |      40 |      100 |       0 |   66.66 | 19                
  bookings.ts      |      40 |      100 |       0 |   66.66 | 7                 
  client.ts        |     100 |    94.11 |    87.5 |     100 | 34                
  events.ts        |      50 |      100 |       0 |    87.5 | 24                
 src/components    |   96.26 |    95.32 |   94.11 |    97.5 |                   
  ...eatsModal.tsx |   93.33 |    83.33 |     100 |     100 | 25                
  BookingModal.tsx |      92 |    85.71 |   83.33 |   95.83 | 70                
  Modal.tsx        |     100 |       75 |     100 |     100 | 33                
  Pagination.tsx   |      80 |      100 |   66.66 |      75 | 12                
  ...chFilters.tsx |    90.9 |      100 |   85.71 |      90 | 22                
 src/context       |   96.07 |       90 |   88.88 |     100 |                   
  ...tProvider.tsx |      90 |      100 |      75 |     100 |                   
  auth-context.ts  |      80 |       50 |     100 |     100 | 21                
  toast-context.ts |     100 |      100 |      50 |     100 |                   
 src/hooks         |   94.73 |       60 |     100 |     100 |                   
  useLoad.ts       |    91.3 |       50 |     100 |     100 | 23-28             
 src/pages         |   91.42 |    84.69 |   88.63 |   93.61 |                   
  ...etailPage.tsx |      75 |    83.33 |      60 |      75 | 50-55             
  EventsPage.tsx   |   95.23 |       92 |     100 |     100 | 34,69             
  LandingPage.tsx  |      20 |        0 |       0 |      20 | 13-52             
  LoginPage.tsx    |   93.75 |     87.5 |     100 |     100 | 19                
  ...kingsPage.tsx |     100 |    93.33 |     100 |     100 | 72                
  RegisterPage.tsx |   94.73 |     87.5 |     100 |     100 | 22                
-------------------|---------|----------|---------|---------|-------------------

=============================== Coverage summary ===============================
Statements   : 92.01% ( 369/401 )
Branches     : 90.12% ( 219/243 )
Functions    : 84.61% ( 132/156 )
Lines        : 96.2% ( 330/343 )
================================================================================
```
