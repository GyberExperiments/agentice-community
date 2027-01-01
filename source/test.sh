#!/bin/sh
set -eu
timeout 1800 cargo test --locked --lib -p agent_ui -p sidebar -p theme_settings -p ui --features util/debug-embed -- test_starter_keeps_the_draft_local test_second_enter test_move_up_in_empty_editor test_quote_as_markdown test_thread_activity_label semantic_colors_take_the_plate_foreground a_static_theme_keeps_its_family toggling_a_static_theme
