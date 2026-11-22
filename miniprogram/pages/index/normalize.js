const SLOTS = ['left_alt', 'primary', 'right_alt'];

function normalize(payload) {
  if (!payload || payload.schema_version !== 'gfig-ui/2.0') {
    throw new Error('SCHEMA_VERSION_MISMATCH');
  }
  const grid = payload.grid;
  if (!grid || !Number.isInteger(grid.primary_count) ||
      grid.primary_count < 2 || grid.primary_count > 4) {
    throw new Error('BAD_PRIMARY_COUNT');
  }
  if (!Array.isArray(grid.slots) || grid.slots.length !== 3 ||
      grid.slots.join('|') !== SLOTS.join('|')) {
    throw new Error('BAD_SLOTS');
  }
  if (!Array.isArray(payload.cells) ||
      payload.cells.length !== grid.primary_count * 3) {
    throw new Error('CARD_COUNT_MISMATCH');
  }

  const out = [];
  for (let p = 0; p < grid.primary_count; p++) {
    const row = [];
    grid.slots.forEach(function (slot, v) {
      const cell = payload.cells.find(function (c) {
        return c.primary_index === p && c.slot === slot;
      });
      const tag = 'P' + (p + 1) + '-' + slot;
      if (!cell) throw new Error('MISSING_CELL ' + tag);
      if (typeof cell.full_input !== 'string' || !cell.full_input.trim()) {
        throw new Error('MISSING_FULL_INPUT ' + tag);
      }
      if (cell.content_kind !== 'full_input') {
        throw new Error('CONTENT_KIND_MISMATCH ' + tag);
      }
      if (cell.slot_index !== v) throw new Error('SLOT_INDEX_MISMATCH ' + tag);
      if (cell.is_primary !== (slot === 'primary')) {
        throw new Error('IS_PRIMARY_MISMATCH ' + tag);
      }
      row.push(cell);
    });
    out.push({ id: 'P' + (p + 1), slots: row });
  }

  const total = out.reduce(function (n, r) { return n + r.slots.length; }, 0);
  if (total !== grid.primary_count * 3) throw new Error('CARD_COUNT_MISMATCH');
  return out;
}

function flatten(primaries) {
  return primaries.reduce(function (acc, r) { return acc.concat(r.slots); }, []);
}

module.exports = { SLOTS: SLOTS, normalize: normalize, flatten: flatten };
