from typing import List, Optional, Tuple
from src.models.appliance import Appliance


def appliance_power_at(
    appliance: Appliance,
    minute_t: int,
    start_t: int,
    surge_duration_min: int = 1,
) -> float:
  """Menghitung kebutuhan daya alat pada menit ke-minute_t jika dimulai di start_t."""
  if minute_t - start_t < surge_duration_min:
    return max(appliance.normal_watt, appliance.startup_watt)
  return appliance.normal_watt


def is_feasible_placement(
    start_t: int,
    appliance: Appliance,
    base_load: List[float],
    current_load: List[float],
    capacity_w: float,
    surge_duration_min: int = 1,
) -> Tuple[bool, Optional[str]]:
  """Memeriksa kelayakan penempatan alat mulai dari start_t hingga start_t + duration_min."""
  end_t = start_t + appliance.duration_min
  horizon = len(base_load)

  if start_t < 0 or end_t > horizon:
    return False, "Di luar rentang waktu simulasi"
  if end_t > appliance.deadline_min:
    return False, f"Melewati deadline ({end_t} > {appliance.deadline_min})"

  for t in range(start_t, end_t):
    app_power = appliance_power_at(appliance, t, start_t, surge_duration_min)
    total_power = base_load[t] + current_load[t] + app_power
    if total_power > capacity_w:
      return (
          False,
          f"Batas daya terlampaui di menit ke-{t} ({total_power:.1f}W >"
          f" {capacity_w:.1f}W)",
      )

  return True, None