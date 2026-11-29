# Change Log

Format of Change Log.md in a run folder that moves, renames, copies or removes Drive items (G30-07, G32-21, G32-22), and of the snapshot records a records-only run keeps in Run Log.md (G21-13). The log is a Markdown table with one row per operation, in the order performed. The common columns appear in every log; a group of columns is added when the run does that kind of work, and a cell that does not apply is left empty.

## Common columns

| Column | Content |
|---|---|
| timestamp | When the operation was performed, in UTC (G00-37) |
| file_id | Drive ID of the item operated on |
| action | move, rename, copy, create, replace, remove or snapshot |
| old_name | Name before the operation |
| new_name | Name after the operation |
| old_parent | Parent folder ID before the operation |
| new_parent | Parent folder ID after the operation |
| outcome | Done, Failed or Blocked, with the reason where not Done |
| new_id | Drive ID of a copy, where copying is explicitly justified (G30-07) |

## Intake (G20-06)

| Column | Content |
|---|---|
| classification | The entity, purpose, date and status identified, and the rationale |
| verification | How the classification and the final placement were verified |
| unresolved | The open question, where the item stays unresolved (G00-09) |

## Disposal (G16-07)

| Column | Content |
|---|---|
| retention_class | The record's retention class (G16-02) |
| trigger_date | The date its retention period ran from (G16-03) |
| schedule_entry | The retention schedule entry applied (G16-10) |
| owner_instruction | The owner's instruction naming the records or class |

## Organogram snapshot (G21-13)

| Column | Content |
|---|---|
| snapshot_id | Drive ID of the snapshot |
| current_id | Drive ID of the current organogram |
| sources | The sources of the change |
| reason | Why the organogram changed |
| generated_utc | Generation timestamp of the snapshotted text |
| ownership_as_of | The ownership-as-of date of the snapshotted text |
