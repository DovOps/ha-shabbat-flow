# Implementation plan

Capture sparse House setup booleans as per-room supported options in the frozen workspace. Add sparse dated overrides indexed by segment and room. Expand after validating availability into ordinary per-load demands, then use the existing merger, thermal contracts and exclusions. Keep fan Off exceptions bounded to existing rest intervals.

Version the lighting changeover policy in newly built workspaces. Use role and room metadata, keep distinct instants in chronological order, and order the actual service work. Recheck incoming state at dispatch, including after a delayed update or restart. Preserve the existing ledger and deadlines. Reuse the same gate during immediate application. Test with fictional HA targets and clocks before a separately authorized local development installation.

Reuse the temperature, scheduled and leave-unchanged policy editor and power dispatch. Label the scheduled policy explicitly and expose the same choice in bedrooms. Keep any previous thermal parameters in a validated inactive field in the draft, separate from the runtime thermal policy. Use the existing one-policy-per-unit rule for all aliases. Verify the switch with a real HA service spy and a bilingual selector.
