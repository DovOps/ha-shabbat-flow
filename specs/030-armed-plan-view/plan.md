# Plan
1. Project a frozen execution run into a compact read-only presentation model using the frozen bundle for labels and room grouping.
2. Expose projection through existing admin execution API. Add dedicated responsive page, room timeline and chronological view with saved PDF/print commands.
3. Extend existing PDF service/renderer and route run-specific reminder links through the HA panel; add entry links beside existing armed status.
4. Verify with fictional fixtures and a private read-only export of the current armed plan, render/inspect PDF pages, run compatibility/regression checks and update docs/status. Preserve all live execution state. Production rollout requires the existing separate deployment authorization.
