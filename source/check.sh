#!/bin/sh
set -eu
grep -q 'workspace.open_panel::<agent_ui::AgentPanel>' crates/zed/src/zed.rs
grep -q 'multi_workspace.open_sidebar(cx)' crates/zed/src/zed.rs
grep -q 'focus_next_thread_needing_attention' crates/sidebar/src/sidebar.rs
grep -q 'thread_activity_label' crates/sidebar/src/sidebar.rs
grep -rq 'fn quote_selection_in_reply' crates/agent_ui/src
grep -rq 'fn render_prompt_navigation' crates/agent_ui/src
grep -rq 'test_second_enter_does_not_cancel_running_turn' crates/agent_ui/src
grep -rq 'test_move_up_in_empty_editor_recalls_last_prompt' crates/agent_ui/src
grep -q 'title_bar_foreground' crates/title_bar/src/title_bar.rs
grep -q 'self.render_attention_inbox(cx)' crates/sidebar/src/sidebar.rs
grep -q 'fn attention_candidates' crates/sidebar/src/sidebar.rs
grep -q 'self.render_chat_starters(cx)' crates/agent_ui/src/conversation_view/thread_view.rs
grep -q 'configure-chat-provider' crates/agent_ui/src/agent_panel.rs
grep -q 'fn render_chat_title' crates/sidebar/src/sidebar.rs
grep -q 'Label::new(self.agent_display_name.clone())' crates/agent_ui/src/conversation_view/thread_view.rs
grep -q 'Label::new("You")' crates/agent_ui/src/conversation_view/thread_view.rs
grep -q 'fn test_starter_keeps_the_draft_local' crates/agent_ui/src/conversation_view.rs
if grep -q 'else if v2_empty_state' crates/agent_ui/src/conversation_view/thread_view.rs; then
    echo "New chats need a visible, auto-height composer" >&2
    exit 1
fi
grep -Fq 'option_env!("COMMUNITY_APP_ID")' crates/release_channel/src/lib.rs
grep -Fq 'option_env!("COMMUNITY_NAME")' crates/release_channel/src/lib.rs
grep -Fq 'std::env::var_os("PRODUCT_ICON_PNG")' crates/zed/build.rs
grep -Fq 'option_env!("COMMUNITY_NAME").unwrap_or("Community")' crates/sidebar/src/sidebar.rs
