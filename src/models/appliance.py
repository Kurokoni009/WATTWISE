from dataclasses import dataclass


@dataclass(frozen=True)
class Appliance:
  appliance_id: int
  name: str
  normal_watt: float
  startup_watt: float
  duration_min: int
  priority: int
  deadline_min: int
  schedulable_type: str = "shiftable"
