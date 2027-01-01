// Restore focus when the user reorders tabs.
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub struct TabId(pub u32);

pub fn restore_focus(
    tabs: &[TabId],
    selected: TabId,
) -> Option<usize> {
    tabs.iter().position(|tab| *tab == selected)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn follows_the_tab_after_reorder() {
        let editor = TabId(1);
        let terminal = TabId(2);
        let mut tabs = [editor, terminal];

        tabs.swap(0, 1);
        assert_eq!(restore_focus(&tabs, terminal), Some(0));
    }

    #[test]
    fn leaves_a_closed_tab_alone() {
        let tabs = [TabId(1)];
        assert_eq!(restore_focus(&tabs, TabId(2)), None);
    }
}
