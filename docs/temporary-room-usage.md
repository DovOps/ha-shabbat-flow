# Temporary room usage

A room can be a sleeping area for part of one dated Shabbat or Yom Tov plan without becoming a permanent bedroom.

In Plan, open a common room and choose **Use as sleeping area**, or use **+ Add temporary room usage** under the whole-period choices. Choose the room and dates, review the inherited sleep times, and save the assignment. The normal planner keeps only the compact entry when there are no assignments.

The default requests mapped main and night lighting Off. Under **Customize**, preserve selected night lighting, leave a category unchanged, or follow ordinary room policy. Fans and other devices retain their independent activity settings. Whole-period lighting and climate exclusions still apply.

**Sleeping comfort** uses a configured sleeping profile's lead/release timing and the destination physical zone's existing climate policy. It keeps that zone's direction, target source, tolerances and dwell rules. If no suitable sleeping profile is available, choose one or select another HVAC behavior; the planner does not invent temperatures. Scheduled and temperature-controlled demand must match the zone's policy for this dated plan. Changing controller type or relinquishing temperature control for only part of a window is not supported.

Preview shows the assignment, the effective lighting/HVAC timeline and ordinary actions suppressed or deferred. At the end, ordinary scheduling resumes: an 08:00 lighting request deferred by an assignment ending at 09:00 becomes a 09:00 request. If ordinary lighting should remain Off, no On is added. An unknown prior state stays unknown. External automations and manual changes can still affect devices.

Save the draft in this browser to keep it through reload/restart; use the existing saved-draft route or Load saved draft to reopen it. Exported plans and print/PDF reports retain the dates and choices. Imported preview data is discarded and must be compiled again. Removing an assignment restores ordinary draft scheduling without editing House setup. Overlapping assignments are rejected. Shared lighting and protected/external-release mappings require ownership review; shared HVAC demand remains active while another room needs it.

Assignments never recur in a fresh weekly plan and are not copied by Copy previous day. An explicit same-period replacement retains the original assignments for review. Existing armed runs retain their frozen source and events; editing a draft does not change them.

This feature is implemented and locally verified, not deployed or physically accepted. See [specification](../specs/037-temporary-room-usage/spec.md) and [verification](../specs/037-temporary-room-usage/verification.md).
