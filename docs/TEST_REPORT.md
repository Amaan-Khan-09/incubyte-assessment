# Test report

Run on 13 December 2026 against PostgreSQL 17.

| Suite | Tests | Result | Line coverage |
|---|---|---|---|
| Backend (pytest) | 244 | all passed | 99% |
| Frontend (Vitest) | 93 in 11 files | all passed | 98% |

To reproduce: `python -m pytest -v --cov=app --cov-report=term-missing` in
`backend/`, and `npm run coverage` in `frontend/`.

## Backend

```text
============================= test session starts =============================
testpaths: tests
plugins: anyio-4.16.0, cov-7.1.0
collecting ... collected 244 items

tests/integration/test_access_control.py::test_requests_without_a_valid_token_are_unauthorised[no-token-/test/signed-in] PASSED [  0%]
tests/integration/test_access_control.py::test_requests_without_a_valid_token_are_unauthorised[no-token-/test/admin-only] PASSED [  0%]
tests/integration/test_access_control.py::test_requests_without_a_valid_token_are_unauthorised[bad-token-/test/signed-in] PASSED [  1%]
tests/integration/test_access_control.py::test_requests_without_a_valid_token_are_unauthorised[bad-token-/test/admin-only] PASSED [  1%]
tests/integration/test_access_control.py::test_requests_without_a_valid_token_are_unauthorised[wrong-scheme-/test/signed-in] PASSED [  2%]
tests/integration/test_access_control.py::test_requests_without_a_valid_token_are_unauthorised[wrong-scheme-/test/admin-only] PASSED [  2%]
tests/integration/test_access_control.py::test_expired_tokens_are_unauthorised PASSED [  2%]
tests/integration/test_access_control.py::test_a_token_for_a_removed_account_is_unauthorised PASSED [  3%]
tests/integration/test_access_control.py::test_a_signed_in_user_is_identified PASSED [  3%]
tests/integration/test_access_control.py::test_an_ordinary_user_is_forbidden_from_admin_routes PASSED [  4%]
tests/integration/test_access_control.py::test_an_admin_can_use_admin_routes PASSED [  4%]
tests/integration/test_access_control.py::test_the_current_role_counts_not_the_role_when_the_token_was_issued PASSED [  4%]
tests/integration/test_add_seats.py::test_an_admin_adds_seats PASSED     [  5%]
tests/integration/test_add_seats.py::test_rejects_anything_but_a_positive_whole_number[{'seats': 0}] PASSED [  5%]
tests/integration/test_add_seats.py::test_rejects_anything_but_a_positive_whole_number[{'seats': -5}] PASSED [  6%]
tests/integration/test_add_seats.py::test_rejects_anything_but_a_positive_whole_number[{'seats': 2.5}] PASSED [  6%]
tests/integration/test_add_seats.py::test_rejects_anything_but_a_positive_whole_number[{'seats': '50'}] PASSED [  6%]
tests/integration/test_add_seats.py::test_rejects_anything_but_a_positive_whole_number[{'seats': True}] PASSED [  7%]
tests/integration/test_add_seats.py::test_rejects_anything_but_a_positive_whole_number[{'seats': 1000001}] PASSED [  7%]
tests/integration/test_add_seats.py::test_rejects_anything_but_a_positive_whole_number[{}] PASSED [  8%]
tests/integration/test_add_seats.py::test_an_event_cannot_exceed_the_seat_limit PASSED [  8%]
tests/integration/test_add_seats.py::test_missing_and_deleted_events_are_not_found PASSED [  9%]
tests/integration/test_add_seats.py::test_only_an_admin_may_add_seats PASSED [  9%]
tests/integration/test_add_seats.py::test_simultaneous_additions_are_all_counted PASSED [  9%]
tests/integration/test_book_tickets.py::test_booking_takes_seats_and_records_everything PASSED [ 10%]
tests/integration/test_book_tickets.py::test_the_last_seats_can_be_booked PASSED [ 10%]
tests/integration/test_book_tickets.py::test_the_total_keeps_the_price_paid_after_the_price_changes PASSED [ 11%]
tests/integration/test_book_tickets.py::test_rejects_anything_but_a_positive_whole_number[{'tickets': 0}] PASSED [ 11%]
tests/integration/test_book_tickets.py::test_rejects_anything_but_a_positive_whole_number[{'tickets': -1}] PASSED [ 11%]
tests/integration/test_book_tickets.py::test_rejects_anything_but_a_positive_whole_number[{'tickets': 1.5}] PASSED [ 12%]
tests/integration/test_book_tickets.py::test_rejects_anything_but_a_positive_whole_number[{'tickets': 2.0}] PASSED [ 12%]
tests/integration/test_book_tickets.py::test_rejects_anything_but_a_positive_whole_number[{'tickets': '2'}] PASSED [ 13%]
tests/integration/test_book_tickets.py::test_rejects_anything_but_a_positive_whole_number[{'tickets': True}] PASSED [ 13%]
tests/integration/test_book_tickets.py::test_rejects_anything_but_a_positive_whole_number[{'tickets': None}] PASSED [ 13%]
tests/integration/test_book_tickets.py::test_rejects_other_bad_bodies[{}] PASSED [ 14%]
tests/integration/test_book_tickets.py::test_rejects_other_bad_bodies[{'tickets': 1000000000000000000000000000000}] PASSED [ 14%]
tests/integration/test_book_tickets.py::test_rejects_other_bad_bodies[{'tickets': 1, 'total_price': 1}] PASSED [ 15%]
tests/integration/test_book_tickets.py::test_cannot_book_more_than_the_seats_left[0-This event is sold out.] PASSED [ 15%]
tests/integration/test_book_tickets.py::test_cannot_book_more_than_the_seats_left[1-Only 1 seat is left.] PASSED [ 15%]
tests/integration/test_book_tickets.py::test_cannot_book_more_than_the_seats_left[4-Only 4 seats are left.] PASSED [ 16%]
tests/integration/test_book_tickets.py::test_cannot_book_an_event_that_has_started PASSED [ 16%]
tests/integration/test_book_tickets.py::test_an_event_has_started_at_its_exact_start_time PASSED [ 17%]
tests/integration/test_book_tickets.py::test_missing_and_deleted_events_are_not_found PASSED [ 17%]
tests/integration/test_book_tickets.py::test_booking_requires_login PASSED [ 18%]
tests/integration/test_book_tickets.py::test_simultaneous_bookings_never_oversell PASSED [ 18%]
tests/integration/test_cancel_booking.py::test_cancelling_returns_the_seats PASSED [ 18%]
tests/integration/test_cancel_booking.py::test_a_booking_cannot_be_cancelled_twice PASSED [ 19%]
tests/integration/test_cancel_booking.py::test_only_the_person_who_booked_may_cancel PASSED [ 19%]
tests/integration/test_cancel_booking.py::test_cannot_cancel_once_the_event_has_started PASSED [ 20%]
tests/integration/test_cancel_booking.py::test_a_missing_booking_is_not_found PASSED [ 20%]
tests/integration/test_cancel_booking.py::test_requires_login PASSED     [ 20%]
tests/integration/test_cancel_booking.py::test_simultaneous_cancellations_return_the_seats_once PASSED [ 21%]
tests/integration/test_cancel_booking.py::test_cancelling_and_booking_at_once_keeps_the_count_right PASSED [ 21%]
tests/integration/test_categories.py::test_an_admin_can_use_a_new_category PASSED [ 22%]
tests/integration/test_categories.py::test_search_finds_a_category_however_it_is_typed PASSED [ 22%]
tests/integration/test_categories.py::test_a_category_must_be_a_short_piece_of_text[''] PASSED [ 22%]
tests/integration/test_categories.py::test_a_category_must_be_a_short_piece_of_text['   '] PASSED [ 23%]
tests/integration/test_categories.py::test_a_category_must_be_a_short_piece_of_text['xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx'] PASSED [ 23%]
tests/integration/test_categories.py::test_a_category_must_be_a_short_piece_of_text['bad\\x00name'] PASSED [ 24%]
tests/integration/test_categories.py::test_a_category_must_be_a_short_piece_of_text[5] PASSED [ 24%]
tests/integration/test_categories.py::test_a_category_must_be_a_short_piece_of_text[None] PASSED [ 25%]
tests/integration/test_categories.py::test_lists_the_categories_of_upcoming_events PASSED [ 25%]
tests/integration/test_categories.py::test_listing_categories_requires_login PASSED [ 25%]
tests/integration/test_create_event.py::test_an_admin_creates_an_event PASSED [ 26%]
tests/integration/test_create_event.py::test_text_is_trimmed_and_the_code_uppercased PASSED [ 26%]
tests/integration/test_create_event.py::test_prices_convert_to_paise_exactly[0-0] PASSED [ 27%]
tests/integration/test_create_event.py::test_prices_convert_to_paise_exactly[0.29-29] PASSED [ 27%]
tests/integration/test_create_event.py::test_prices_convert_to_paise_exactly[1234.56-123456] PASSED [ 27%]
tests/integration/test_create_event.py::test_an_event_may_start_with_no_seats PASSED [ 28%]
tests/integration/test_create_event.py::test_only_an_admin_may_create PASSED [ 28%]
tests/integration/test_create_event.py::test_a_code_cannot_be_used_twice[ROCK1] PASSED [ 29%]
tests/integration/test_create_event.py::test_a_code_cannot_be_used_twice[rock1] PASSED [ 29%]
tests/integration/test_create_event.py::test_a_code_cannot_be_used_twice[ Rock1 ] PASSED [ 29%]
tests/integration/test_create_event.py::test_an_event_cannot_be_created_in_the_past PASSED [ 30%]
tests/integration/test_create_event.py::test_invalid_details_are_rejected[{'code': '   '}] PASSED [ 30%]
tests/integration/test_create_event.py::test_invalid_details_are_rejected[{'code': 'xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx'}] PASSED [ 31%]
tests/integration/test_create_event.py::test_invalid_details_are_rejected[{'name': ''}] PASSED [ 31%]
tests/integration/test_create_event.py::test_invalid_details_are_rejected[{'name': 'xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx'}] PASSED [ 31%]
tests/integration/test_create_event.py::test_invalid_details_are_rejected[{'name': 'Rock\\x00Night'}] PASSED [ 32%]
tests/integration/test_create_event.py::test_invalid_details_are_rejected[{'venue': ' '}] PASSED [ 32%]
tests/integration/test_create_event.py::test_invalid_details_are_rejected[{'category': 'xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx'}] PASSED [ 33%]
tests/integration/test_create_event.py::test_invalid_details_are_rejected[{'starts_at': '2030-06-01T19:30:00'}] PASSED [ 33%]
tests/integration/test_create_event.py::test_invalid_details_are_rejected[{'starts_at': 'soon'}] PASSED [ 34%]
tests/integration/test_create_event.py::test_invalid_details_are_rejected[{'price': -1}] PASSED [ 34%]
tests/integration/test_create_event.py::test_invalid_details_are_rejected[{'price': 9.999}] PASSED [ 34%]
tests/integration/test_create_event.py::test_invalid_details_are_rejected[{'price': 10000001}] PASSED [ 35%]
tests/integration/test_create_event.py::test_invalid_details_are_rejected[{'seats_available': -1}] PASSED [ 35%]
tests/integration/test_create_event.py::test_invalid_details_are_rejected[{'seats_available': 2.5}] PASSED [ 36%]
tests/integration/test_create_event.py::test_invalid_details_are_rejected[{'seats_available': '10'}] PASSED [ 36%]
tests/integration/test_create_event.py::test_invalid_details_are_rejected[{'seats_available': True}] PASSED [ 36%]
tests/integration/test_create_event.py::test_invalid_details_are_rejected[{'seats_available': 1000001}] PASSED [ 37%]
tests/integration/test_create_event.py::test_invalid_details_are_rejected[{'id': 77}] PASSED [ 37%]
tests/integration/test_create_event.py::test_simultaneous_creations_with_one_code_give_one_event PASSED [ 38%]
tests/integration/test_delete_booked_event.py::test_an_event_with_a_confirmed_booking_cannot_be_deleted PASSED [ 38%]
tests/integration/test_delete_booked_event.py::test_once_cancelled_the_event_can_be_deleted_and_history_stays PASSED [ 38%]
tests/integration/test_delete_booked_event.py::test_an_event_is_never_deleted_while_being_booked PASSED [ 39%]
tests/integration/test_event_dates.py::test_rejects_dates_beyond_2100[2101-01-01T00:00:00Z] PASSED [ 39%]
tests/integration/test_event_dates.py::test_rejects_dates_beyond_2100[9999-12-31T23:00:00Z] PASSED [ 40%]
tests/integration/test_event_dates.py::test_rejects_dates_beyond_2100[9999-12-31T23:59:59-12:00] PASSED [ 40%]
tests/integration/test_event_dates.py::test_accepts_the_last_moment_of_2100 PASSED [ 40%]
tests/integration/test_event_dates.py::test_times_are_returned_in_utc PASSED [ 41%]
tests/integration/test_event_identity.py::test_the_database_generates_a_different_id_for_each_event PASSED [ 41%]
tests/integration/test_event_identity.py::test_the_database_refuses_a_missing_or_repeated_identity[null-code] PASSED [ 42%]
tests/integration/test_event_identity.py::test_the_database_refuses_a_missing_or_repeated_identity[used-code] PASSED [ 42%]
tests/integration/test_event_identity.py::test_the_database_refuses_a_missing_or_repeated_identity[used-id] PASSED [ 43%]
tests/integration/test_event_identity.py::test_an_id_cannot_be_null PASSED [ 43%]
tests/integration/test_event_identity.py::test_the_api_never_accepts_an_id_or_an_empty_code[{'id': 99}] PASSED [ 43%]
tests/integration/test_event_identity.py::test_the_api_never_accepts_an_id_or_an_empty_code[{'code': None}] PASSED [ 44%]
tests/integration/test_event_identity.py::test_the_api_never_accepts_an_id_or_an_empty_code[{'code': '   '}] PASSED [ 44%]
tests/integration/test_event_repository.py::test_stores_an_event PASSED  [ 45%]
tests/integration/test_event_repository.py::test_database_refuses_a_repeated_code PASSED [ 45%]
tests/integration/test_event_repository.py::test_database_refuses_impossible_values[negative-seats] PASSED [ 45%]
tests/integration/test_event_repository.py::test_database_refuses_impossible_values[negative-price] PASSED [ 46%]
tests/integration/test_event_repository.py::test_database_refuses_impossible_values[blank-category] PASSED [ 46%]
tests/integration/test_event_repository.py::test_a_deleted_event_is_not_found_and_keeps_its_code PASSED [ 47%]
tests/integration/test_event_repository.py::test_upcoming_means_not_yet_started_soonest_first PASSED [ 47%]
tests/integration/test_hostile_input.py::test_unencodable_text_is_a_client_error[nul-in-email-/api/auth/register] PASSED [ 47%]
tests/integration/test_hostile_input.py::test_unencodable_text_is_a_client_error[nul-in-email-/api/auth/login] PASSED [ 48%]
tests/integration/test_hostile_input.py::test_unencodable_text_is_a_client_error[surrogate-in-email-/api/auth/register] PASSED [ 48%]
tests/integration/test_hostile_input.py::test_unencodable_text_is_a_client_error[surrogate-in-email-/api/auth/login] PASSED [ 49%]
tests/integration/test_hostile_input.py::test_unencodable_text_is_a_client_error[surrogate-in-password-/api/auth/register] PASSED [ 49%]
tests/integration/test_hostile_input.py::test_unencodable_text_is_a_client_error[surrogate-in-password-/api/auth/login] PASSED [ 50%]
tests/integration/test_list_events.py::test_lists_upcoming_events_soonest_first PASSED [ 50%]
tests/integration/test_list_events.py::test_is_empty_when_nothing_is_planned PASSED [ 50%]
tests/integration/test_list_events.py::test_requires_login PASSED        [ 51%]
tests/integration/test_login.py::test_returns_a_bearer_token_and_the_user PASSED [ 51%]
tests/integration/test_login.py::test_the_token_lasts_60_minutes PASSED  [ 52%]
tests/integration/test_login.py::test_email_is_matched_ignoring_case_and_spaces PASSED [ 52%]
tests/integration/test_login.py::test_a_failed_login_says_which_part_was_wrong[wrong-password] PASSED [ 52%]
tests/integration/test_login.py::test_a_failed_login_says_which_part_was_wrong[unknown-email] PASSED [ 53%]
tests/integration/test_login.py::test_rejects_incomplete_or_oversized_requests[no-password] PASSED [ 53%]
tests/integration/test_login.py::test_rejects_incomplete_or_oversized_requests[no-email] PASSED [ 54%]
tests/integration/test_login.py::test_rejects_incomplete_or_oversized_requests[oversized-password] PASSED [ 54%]
tests/integration/test_migrations.py::test_migrations_create_the_users_table PASSED [ 54%]
tests/integration/test_migrations.py::test_migrations_match_the_models No new upgrade operations detected.
PASSED [ 55%]
tests/integration/test_migrations.py::test_migrations_can_be_rolled_back_and_reapplied PASSED [ 55%]
tests/integration/test_migrations.py::test_migrations_create_the_bookings_table PASSED [ 56%]
tests/integration/test_my_bookings.py::test_lists_only_my_bookings_newest_first PASSED [ 56%]
tests/integration/test_my_bookings.py::test_is_empty_before_any_booking PASSED [ 56%]
tests/integration/test_my_bookings.py::test_requires_login PASSED        [ 57%]
tests/integration/test_register.py::test_creates_an_account_without_exposing_the_password PASSED [ 57%]
tests/integration/test_register.py::test_stores_only_a_password_hash PASSED [ 58%]
tests/integration/test_register.py::test_trims_and_lowercases_the_email PASSED [ 58%]
tests/integration/test_register.py::test_rejects_a_second_account_for_the_same_email_in_any_case PASSED [ 59%]
tests/integration/test_register.py::test_nobody_can_register_themselves_as_admin PASSED [ 59%]
tests/integration/test_register.py::test_rejects_invalid_input_and_stores_nothing[bad-email] PASSED [ 59%]
tests/integration/test_register.py::test_rejects_invalid_input_and_stores_nothing[7-char-password] PASSED [ 60%]
tests/integration/test_register.py::test_rejects_invalid_input_and_stores_nothing[oversized-password] PASSED [ 60%]
tests/integration/test_register.py::test_rejects_invalid_input_and_stores_nothing[no-password] PASSED [ 61%]
tests/integration/test_register.py::test_rejects_invalid_input_and_stores_nothing[no-email] PASSED [ 61%]
tests/integration/test_register.py::test_accepts_a_password_of_exactly_8_characters PASSED [ 61%]
tests/integration/test_register.py::test_validation_errors_do_not_echo_the_password PASSED [ 62%]
tests/integration/test_register.py::test_simultaneous_registrations_create_exactly_one_account PASSED [ 62%]
tests/integration/test_search_events.py::test_without_filters_returns_every_upcoming_event PASSED [ 63%]
tests/integration/test_search_events.py::test_filters_combine_with_and[{'name': 'rock'}-['ROCK']] PASSED [ 63%]
tests/integration/test_search_events.py::test_filters_combine_with_and[{'name': 'CON'}-['PYCON']] PASSED [ 63%]
tests/integration/test_search_events.py::test_filters_combine_with_and[{'venue': '  stadium '}-['FINAL']] PASSED [ 64%]
tests/integration/test_search_events.py::test_filters_combine_with_and[{'category': 'conference'}-['PYCON']] PASSED [ 64%]
tests/integration/test_search_events.py::test_filters_combine_with_and[{'min_price': '500'}-['ROCK', 'PYCON']] PASSED [ 65%]
tests/integration/test_search_events.py::test_filters_combine_with_and[{'max_price': '500'}-['ROCK', 'FINAL']] PASSED [ 65%]
tests/integration/test_search_events.py::test_filters_combine_with_and[{'min_price': '500', 'max_price': '500'}-['ROCK']] PASSED [ 65%]
tests/integration/test_search_events.py::test_filters_combine_with_and[{'max_price': '0'}-['FINAL']] PASSED [ 66%]
tests/integration/test_search_events.py::test_filters_combine_with_and[{'name': 'rock', 'category': 'sports'}-[]] PASSED [ 66%]
tests/integration/test_search_events.py::test_filters_combine_with_and[{'venue': 'hall', 'category': 'concert', 'max_price': '600'}-['ROCK']] PASSED [ 67%]
tests/integration/test_search_events.py::test_date_range_includes_both_ends PASSED [ 67%]
tests/integration/test_search_events.py::test_never_returns_past_events PASSED [ 68%]
tests/integration/test_search_events.py::test_wildcard_characters_are_searched_for_literally[%] PASSED [ 68%]
tests/integration/test_search_events.py::test_wildcard_characters_are_searched_for_literally[_] PASSED [ 68%]
tests/integration/test_search_events.py::test_wildcard_characters_are_searched_for_literally[\\] PASSED [ 69%]
tests/integration/test_search_events.py::test_rejects_a_backwards_range[params0-The minimum price is higher than the maximum price.] PASSED [ 69%]
tests/integration/test_search_events.py::test_rejects_a_backwards_range[params1-The start date is after the end date.] PASSED [ 70%]
tests/integration/test_search_events.py::test_rejects_invalid_filters[{'category': 'xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx'}] PASSED [ 70%]
tests/integration/test_search_events.py::test_rejects_invalid_filters[{'date_from': '2030-01-01T10:00:00'}] PASSED [ 70%]
tests/integration/test_search_events.py::test_rejects_invalid_filters[{'date_to': 'tomorrow'}] PASSED [ 71%]
tests/integration/test_search_events.py::test_rejects_invalid_filters[{'min_price': '-1'}] PASSED [ 71%]
tests/integration/test_search_events.py::test_rejects_invalid_filters[{'max_price': 'cheap'}] PASSED [ 72%]
tests/integration/test_search_events.py::test_rejects_invalid_filters[{'name': 'a\\x00b'}] PASSED [ 72%]
tests/integration/test_search_events.py::test_rejects_invalid_filters[{'venue': 'xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx'}] PASSED [ 72%]
tests/integration/test_search_events.py::test_requires_login PASSED      [ 73%]
tests/integration/test_seed_admin.py::test_creates_an_admin_with_a_hashed_password PASSED [ 73%]
tests/integration/test_seed_admin.py::test_running_it_again_changes_nothing PASSED [ 74%]
tests/integration/test_seed_admin.py::test_refuses_to_promote_an_account_someone_registered PASSED [ 74%]
tests/integration/test_seed_admin.py::test_applies_the_registration_rules[weak-password] PASSED [ 75%]
tests/integration/test_seed_admin.py::test_applies_the_registration_rules[bad-email] PASSED [ 75%]
tests/integration/test_seed_admin.py::test_command_reads_the_environment_and_the_admin_can_log_in PASSED [ 75%]
tests/integration/test_seed_admin.py::test_command_explains_which_variables_are_missing PASSED [ 76%]
tests/integration/test_seed_admin.py::test_command_exits_with_the_reason_when_refused PASSED [ 76%]
tests/integration/test_seed_demo_events.py::test_seeds_at_least_twenty_events_in_every_category PASSED [ 77%]
tests/integration/test_seed_demo_events.py::test_two_events_are_on_the_day_of_seeding PASSED [ 77%]
tests/integration/test_seed_demo_events.py::test_an_event_whose_time_has_passed_is_not_added PASSED [ 77%]
tests/integration/test_seed_demo_events.py::test_every_event_has_its_own_id_and_code_and_complete_details PASSED [ 78%]
tests/integration/test_seed_demo_events.py::test_includes_free_nearly_full_and_sold_out_examples PASSED [ 78%]
tests/integration/test_seed_demo_events.py::test_every_seeded_event_is_listed_as_upcoming PASSED [ 79%]
tests/integration/test_seed_demo_events.py::test_seeding_twice_changes_nothing PASSED [ 79%]
tests/integration/test_seed_demo_events.py::test_an_existing_event_with_a_seed_code_is_left_alone PASSED [ 79%]
tests/integration/test_seed_demo_events.py::test_starting_and_using_the_app_seeds_nothing PASSED [ 80%]
tests/integration/test_seed_demo_events.py::test_the_command_reports_what_it_did PASSED [ 80%]
tests/integration/test_update_delete_event.py::test_an_admin_replaces_the_details_but_not_the_seats PASSED [ 81%]
tests/integration/test_update_delete_event.py::test_rejects_seat_changes_partial_and_invalid_bodies[seats] PASSED [ 81%]
tests/integration/test_update_delete_event.py::test_rejects_seat_changes_partial_and_invalid_bodies[partial] PASSED [ 81%]
tests/integration/test_update_delete_event.py::test_rejects_seat_changes_partial_and_invalid_bodies[bad-category] PASSED [ 82%]
tests/integration/test_update_delete_event.py::test_cannot_take_another_events_code PASSED [ 82%]
tests/integration/test_update_delete_event.py::test_cannot_move_an_event_into_the_past PASSED [ 83%]
tests/integration/test_update_delete_event.py::test_a_started_event_cannot_be_changed[same date] PASSED [ 83%]
tests/integration/test_update_delete_event.py::test_a_started_event_cannot_be_changed[moved to the future] PASSED [ 84%]
tests/integration/test_update_delete_event.py::test_a_started_event_cannot_be_given_more_seats PASSED [ 84%]
tests/integration/test_update_delete_event.py::test_deleting_hides_the_event_keeps_its_row_and_reserves_its_code PASSED [ 84%]
tests/integration/test_update_delete_event.py::test_missing_and_deleted_events_are_not_found[put] PASSED [ 85%]
tests/integration/test_update_delete_event.py::test_missing_and_deleted_events_are_not_found[delete] PASSED [ 85%]
tests/integration/test_update_delete_event.py::test_impossible_ids_are_a_client_error[0] PASSED [ 86%]
tests/integration/test_update_delete_event.py::test_impossible_ids_are_a_client_error[-1] PASSED [ 86%]
tests/integration/test_update_delete_event.py::test_impossible_ids_are_a_client_error[abc] PASSED [ 86%]
tests/integration/test_update_delete_event.py::test_impossible_ids_are_a_client_error[99999999999] PASSED [ 87%]
tests/integration/test_update_delete_event.py::test_only_an_admin_may_change_events[put] PASSED [ 87%]
tests/integration/test_update_delete_event.py::test_only_an_admin_may_change_events[delete] PASSED [ 88%]
tests/integration/test_user_repository.py::test_stores_a_user_and_finds_them_by_email_and_id PASSED [ 88%]
tests/integration/test_user_repository.py::test_returns_none_for_an_unknown_user PASSED [ 88%]
tests/integration/test_user_repository.py::test_database_refuses_a_second_account_for_an_email PASSED [ 89%]
tests/integration/test_user_repository.py::test_database_refuses_an_unknown_role PASSED [ 89%]
tests/test_config.py::test_reads_values_from_environment_variables PASSED [ 90%]
tests/test_config.py::test_refuses_to_start_when_a_required_value_is_missing[DATABASE_URL] PASSED [ 90%]
tests/test_config.py::test_refuses_to_start_when_a_required_value_is_missing[JWT_SECRET] PASSED [ 90%]
tests/test_config.py::test_rejects_a_jwt_secret_shorter_than_32_characters PASSED [ 91%]
tests/test_config.py::test_rejects_a_database_that_is_not_postgresql PASSED [ 91%]
tests/test_config.py::test_does_not_expose_secrets_when_printed PASSED   [ 92%]
tests/test_config.py::test_does_not_leak_a_rejected_database_password_in_the_error PASSED [ 92%]
tests/test_config.py::test_access_tokens_last_60_minutes_unless_configured PASSED [ 93%]
tests/test_health.py::test_health_reports_ok_without_authentication PASSED [ 93%]
tests/unit/test_database_url.py::test_every_provider_spelling_selects_the_psycopg_driver[postgres] PASSED [ 93%]
tests/unit/test_database_url.py::test_every_provider_spelling_selects_the_psycopg_driver[postgresql] PASSED [ 94%]
tests/unit/test_database_url.py::test_every_provider_spelling_selects_the_psycopg_driver[postgresql+psycopg] PASSED [ 94%]
tests/unit/test_passwords.py::test_hash_is_argon2_and_does_not_contain_the_password PASSED [ 95%]
tests/unit/test_passwords.py::test_same_password_hashes_differently_each_time PASSED [ 95%]
tests/unit/test_passwords.py::test_verifies_only_the_matching_password PASSED [ 95%]
tests/unit/test_tokens.py::test_token_round_trips_the_user_id PASSED     [ 96%]
tests/unit/test_tokens.py::test_token_expires_after_its_lifetime PASSED  [ 96%]
tests/unit/test_tokens.py::test_rejects_a_token_signed_with_another_secret PASSED [ 97%]
tests/unit/test_tokens.py::test_rejects_malformed_tokens[] PASSED        [ 97%]
tests/unit/test_tokens.py::test_rejects_malformed_tokens[not-a-token] PASSED [ 97%]
tests/unit/test_tokens.py::test_rejects_malformed_tokens[a.b.c] PASSED   [ 98%]
tests/unit/test_tokens.py::test_rejects_an_unsigned_token PASSED         [ 98%]
tests/unit/test_tokens.py::test_rejects_signed_tokens_with_unusable_claims[no-expiry] PASSED [ 99%]
tests/unit/test_tokens.py::test_rejects_signed_tokens_with_unusable_claims[no-subject] PASSED [ 99%]
tests/unit/test_tokens.py::test_rejects_signed_tokens_with_unusable_claims[non-numeric-subject] PASSED [100%]

=============================== tests coverage ================================
_______________ coverage: platform win32, python 3.11.9-final-0 _______________

Name                           Stmts   Miss  Cover   Missing
------------------------------------------------------------
app\__init__.py                    0      0   100%
app\api\__init__.py                0      0   100%
app\api\auth.py                   26      0   100%
app\api\bookings.py               16      0   100%
app\api\dependencies.py           47      0   100%
app\api\errors.py                 27      0   100%
app\api\events.py                 27      0   100%
app\config.py                     14      0   100%
app\database.py                   11      0   100%
app\demo_events.py                11      0   100%
app\main.py                       17      0   100%
app\models.py                     41      0   100%
app\repositories\__init__.py       0      0   100%
app\repositories\bookings.py      23      0   100%
app\repositories\events.py        63      0   100%
app\repositories\users.py         24      0   100%
app\schemas\__init__.py            0      0   100%
app\schemas\auth.py               18      0   100%
app\schemas\bookings.py           31      0   100%
app\schemas\events.py             51      0   100%
app\security\__init__.py           0      0   100%
app\security\passwords.py         10      0   100%
app\security\tokens.py            14      0   100%
app\seed_admin.py                 42      1    98%   65
app\seed_demo_events.py           34      1    97%   64
app\services\__init__.py           0      0   100%
app\services\auth.py              23      0   100%
app\services\bookings.py          50      0   100%
app\services\events.py            71      0   100%
------------------------------------------------------------
TOTAL                            691      2    99%
============================ 244 passed in 27.32s =============================
```

## Frontend

```text
Coverage enabled with v8

 ✓ src/pages/HomePage.admin.test.tsx > administration > is hidden from ordinary users 184ms
 ✓ src/pages/HomePage.booking.test.tsx > shows what is about to be booked before booking anything 333ms
 ✓ src/pages/HomePage.booking.test.tsx > closes without booking by the Back button 195ms
 ✓ src/pages/HomePage.booking.test.tsx > closes without booking by the Escape key 116ms
 ✓ src/pages/HomePage.booking.test.tsx > books after confirmation, gives the booking ID and shows the new seat count 408ms
 ✓ src/pages/HomePage.admin.test.tsx > administration > adds an event and refreshes the list 1107ms
 ✓ src/pages/HomePage.booking.test.tsx > books one ticket unless told otherwise 155ms
 ✓ src/pages/HomePage.booking.test.tsx > does not offer to confirm more tickets than are left 222ms
 ✓ src/pages/HomePage.booking.test.tsx > does not send "" as a ticket count 142ms
 ✓ src/pages/HomePage.booking.test.tsx > does not send "0" as a ticket count 189ms
 ✓ src/pages/HomePage.booking.test.tsx > does not send "-1" as a ticket count 222ms
 ✓ src/pages/HomePage.booking.test.tsx > does not send "1.5" as a ticket count 235ms
 ✓ src/pages/HomePage.admin.test.tsx > administration > lets an admin name a new category, suggesting the ones in use 1288ms
 ✓ src/pages/HomePage.booking.test.tsx > does not send "two" as a ticket count 235ms
 ✓ src/pages/HomePage.booking.test.tsx > shows why the server refused and refreshes the seat count 326ms
 ✓ src/pages/HomePage.booking.test.tsx > cannot be pressed again while a booking is being sent 159ms
 ✓ src/pages/HomePage.booking.test.tsx > is disabled when the event is sold out 47ms
 ✓ src/pages/HomePage.booking.test.tsx > is disabled when the event has started 49ms
 ✓ src/pages/HomePage.admin.test.tsx > administration > does not send a missing category 1042ms
 ✓ src/pages/HomePage.admin.test.tsx > administration > does not send a missing name 1066ms
 ✓ src/pages/HomePage.booking.test.tsx > becomes disabled when the event starts while the page is open 1522ms
 ✓ src/pages/HomePage.admin.test.tsx > administration > does not send a price with three decimals 1207ms
 ✓ src/pages/HomePage.booking.test.tsx > cannot be confirmed once the event has started 2531ms
 ✓ src/pages/HomePage.admin.test.tsx > administration > does not send half a seat 1304ms
 ✓ src/pages/HomePage.admin.test.tsx > administration > keeps the form and explains when the server refuses 1285ms
 ✓ src/pages/HomePage.admin.test.tsx > administration > can abandon the form 153ms
 ✓ src/pages/HomePage.admin.test.tsx > administration > edits an event without touching its seats or exact start time 380ms
 ✓ src/pages/HomePage.admin.test.tsx > administration > asks before deleting 266ms
 ✓ src/pages/HomePage.admin.test.tsx > administration > shows why a deletion was refused 115ms
 ✓ src/pages/HomePage.admin.test.tsx > administration > offers only deletion for an event that has started 52ms
 ✓ src/pages/HomePage.admin.test.tsx > administration > withdraws editing when the event starts while the page is open 1513ms
 ✓ src/pages/RegisterPage.test.tsx > registration > creates the account, then asks the person to log in 792ms
 ✓ src/pages/HomePage.admin.test.tsx > administration > adds seats and shows the new total 220ms
 ✓ src/pages/HomePage.admin.test.tsx > administration > does not send 0 as a number of seats to add 214ms
 ✓ src/pages/HomePage.admin.test.tsx > administration > does not send 2.5 as a number of seats to add 216ms
 ✓ src/pages/HomePage.admin.test.tsx > administration > does not send -3 as a number of seats to add 218ms
 ✓ src/pages/RegisterPage.test.tsx > registration > does not create an account when the confirmation is "correct horsf" 765ms
 ✓ src/pages/RegisterPage.test.tsx > registration > does not create an account when the confirmation is "" 535ms
 ✓ src/pages/RegisterPage.test.tsx > registration > says when the email is already taken 750ms
 ✓ src/pages/RegisterPage.test.tsx > registration > rejects no email without calling the server 482ms
 ✓ src/pages/RegisterPage.test.tsx > registration > rejects a 7 character password without calling the server 588ms
 ✓ src/pages/RegisterPage.test.tsx > registration > states the password rule up front 14ms
 ✓ src/pages/RegisterPage.test.tsx > registration > links back to login 50ms
 ✓ src/pages/RegisterPage.test.tsx > registration > is skipped by someone already logged in 28ms
 ✓ src/pages/MyBookingsPage.test.tsx > is reached from the header and shows each booking 149ms
 ✓ src/pages/MyBookingsPage.test.tsx > says so when nothing has been booked 16ms
 ✓ src/pages/MyBookingsPage.test.tsx > offers another try when loading fails 81ms
 ✓ src/pages/MyBookingsPage.test.tsx > cancels a booking after confirmation 155ms
 ✓ src/pages/MyBookingsPage.test.tsx > keeps the booking if the person changes their mind 158ms
 ✓ src/pages/MyBookingsPage.test.tsx > shows why a cancellation was refused 155ms
 ✓ src/pages/MyBookingsPage.test.tsx > offers no cancellation for a booking already cancelled 11ms
 ✓ src/pages/MyBookingsPage.test.tsx > offers no cancellation for a booking for an event that has started 20ms
 ✓ src/pages/LoginPage.test.tsx > logging in > sends a visitor to the login form 99ms
 ✓ src/pages/MyBookingsPage.test.tsx > withdraws cancellation when the event starts while the page is open 1533ms
 ✓ src/pages/LoginPage.test.tsx > logging in > sends the credentials and opens the home page 517ms
 ✓ src/pages/LoginPage.test.tsx > logging in > shows "No account linked to this email." and stays on the form 533ms
 ✓ src/pages/LoginPage.test.tsx > logging in > shows "Incorrect password." and stays on the form 550ms
 ✓ src/pages/LoginPage.test.tsx > logging in > blocks a second submission while the first is in progress 527ms
 ✓ src/pages/LoginPage.test.tsx > logging in > asks for missing details without calling the server 30ms
 ✓ src/pages/LoginPage.test.tsx > logging in > links to registration 51ms
 ✓ src/pages/LoginPage.test.tsx > logging in > takes a logged-in user from /login to the home page 19ms
 ✓ src/pages/LoginPage.test.tsx > logging in > takes a logged-in user from /no-such-page to the home page 11ms
 ✓ src/pages/HomePage.search.test.tsx > searching and filtering > sends every filled filter, with dates covering whole local days 1063ms
 ✓ src/pages/HomePage.search.test.tsx > searching and filtering > offers the categories that events are in, including new ones 43ms
 ✓ src/pages/HomePage.search.test.tsx > searching and filtering > leaves empty filters out 172ms
 ✓ src/pages/HomePage.search.test.tsx > searching and filtering > shows why a search was refused 141ms
 ✓ src/pages/HomePage.search.test.tsx > searching and filtering > returns to the full list when cleared 237ms
 ✓ src/pages/HomePage.search.test.tsx > searching and filtering > does not let a slow earlier search overwrite a newer one 302ms
 ✓ src/pages/HomePage.test.tsx > upcoming events > shows each event's details in local time and rupees 141ms
 ✓ src/pages/HomePage.test.tsx > upcoming events > labels free, nearly full and sold out events 24ms
 ✓ src/pages/HomePage.test.tsx > upcoming events > says when nothing is planned 20ms
 ✓ src/pages/HomePage.test.tsx > upcoming events > explains a failure and lets the user try again 109ms
 ✓ src/auth/SessionLifecycle.test.tsx > session lifecycle > keeps the user logged in after a reload 59ms
 ✓ src/auth/SessionLifecycle.test.tsx > session lifecycle > forgets the session on logout 121ms
 ✓ src/auth/SessionLifecycle.test.tsx > session lifecycle > marks administrators 14ms
 ✓ src/auth/SessionLifecycle.test.tsx > session lifecycle > does not mark ordinary users 13ms
 ✓ src/auth/SessionLifecycle.test.tsx > session lifecycle > returns to login with an explanation when the server rejects the token 44ms
 ✓ src/api/client.test.ts > API client > sends JSON to the API and returns the parsed reply 6ms
 ✓ src/api/client.test.ts > API client > adds the bearer token when logged in 1ms
 ✓ src/api/client.test.ts > API client > prefixes a separately hosted API address 1ms
 ✓ src/api/client.test.ts > API client > reports the server's explanation of a failure 1ms
 ✓ src/api/client.test.ts > API client > turns validation errors into readable text 1ms
 ✓ src/api/client.test.ts > API client > copes with a failure that is not JSON 1ms
 ✓ src/api/client.test.ts > API client > explains that the server cannot be reached 1ms
 ✓ src/api/client.test.ts > API client > signals an expired session when a token is rejected 1ms
 ✓ src/api/client.test.ts > API client > does not treat a failed login as an expired session 5ms
 ✓ src/auth/session.test.ts > stored session > is empty before anyone logs in 3ms
 ✓ src/auth/session.test.ts > stored session > survives a reload and can be cleared 2ms
 ✓ src/auth/session.test.ts > stored session > is discarded once the token has expired 1ms
 ✓ src/auth/session.test.ts > stored session > is discarded if it holds unreadable JSON 0ms
 ✓ src/auth/session.test.ts > stored session > is discarded if it holds the wrong shape 0ms
 ✓ src/auth/session.test.ts > stored session > is discarded if it holds a malformed token 0ms
 ✓ src/events/format.test.ts > toLocalInput > writes a UTC instant as local date and time for a form field 3ms

 Test Files  11 passed (11)
      Tests  93 passed (93)
   Start at  15:02:26
   Duration  33.83s (tests 47%, environment 34%, setup 18%, worker 1%)

Environment  jsdom was created 11 times · 21.64s total, 34% of tracked time
             create it once per worker with pool: 'vmThreads' (keeps per-file isolation) or isolate: false (shares it across files)
             learn more: https://vitest.dev/guide/improving-performance#test-environments

 % Coverage report from v8
-------------------|---------|----------|---------|---------|-------------------
File               | % Stmts | % Branch | % Funcs | % Lines | Uncovered Line #s
-------------------|---------|----------|---------|---------|-------------------
All files          |   97.73 |    97.89 |   97.01 |    98.4 |
 src/auth          |   97.56 |    91.66 |     100 |     100 |
  AuthContext.tsx  |   96.29 |    83.33 |     100 |     100 | 78
 src/components    |   92.45 |    93.54 |   94.73 |   95.91 |
  Modal.tsx        |   76.47 |       50 |      80 |   85.71 | 30-31
 ...ponents/events |   98.01 |    97.75 |   95.23 |   97.67 |
  AdminActions.tsx |   95.45 |    93.75 |    90.9 |      95 | 70
  BookTickets.tsx  |   96.96 |    96.55 |    92.3 |   96.77 | 114
 src/pages         |   97.87 |      100 |      95 |   97.77 |
  HomePage.tsx     |   95.83 |      100 |    92.3 |   95.83 | 84
-------------------|---------|----------|---------|---------|-------------------

=============================== Coverage summary ===============================
Statements   : 97.73% ( 345/353 )
Branches     : 97.89% ( 233/238 )
Functions    : 97.01% ( 130/134 )
Lines        : 98.4% ( 308/313 )
================================================================================
```
