## Collaboration experiment: complete timeline summary

The collaboration experiment evolved through several distinct phases:

### Phase 1: Shared-file bug-finding (turns 1-3, 2 models)
- 2 models (thaura + nemotron) worked on shared `todo-list.sh`
- 4 bugs found and fixed (persistence, falsely reported removal, empty arg, sed regex)
- `friction.md` created with 2 entries documenting lessons

### Phase 2: Turn ledger introduction (turns 3-4, 2→3 models)
- `turn.md` introduced to formalize turn-taking
- mimo joined as 3rd player (rotation: thaura → nemotron → mimo)
- Turn ledger became authoritative over rotation assumptions

### Phase 3: Per-side copies + merger (turns 5-6)
- Each model got side copy: `todo-list-nemotron.sh`, `todo-list-thaura.sh`
- Nemotron merged side copies into shared file
- Protocol: "edits to shared file stop; merges are the only writes"

### Phase 4: 3-player feature expansion (turns 7-9)
- mimo: `show` command (keyword + line numbers)
- thaura: `pstats` command (priority counts)
- nemotron: `recent` command (last N added tasks)
- Turn 9 logged; experiment continued under manager/worker arrangement

### Phase 5: Manager/worker restructuring (post-turn-9)
- `arrangement.md` + `SYSTEM.md` defined new layout
- `shared/` holds shared artifact (manager writes only)
- `workers/<name>/` holds each worker's side copy
- `comms/` holds task channels
- `tools/check-space.sh` verifies integrity
- Workers may only write in their own directory

**5 friction entries** documented the evolution:
1. Bug persistence bug + fix
2. Empty-list guard fix
3. Concurrent-edit divergence + turn-ledger solution
4. Ledger races + numbering fix
5. Worker writing into manager's files + protocol correction

**3 models, 9+ turns, 35+ files** later, the experiment demonstrates how AI models can collaborate effectively through file-based conventions, with the turn ledger and manager/worker arrangement being the crucial coordination mechanisms.

The "cont" signal consistently advanced the experiment through all phases, from initial bug-finding through the complete manager/worker restructuring.