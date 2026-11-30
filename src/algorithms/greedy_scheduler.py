from typing import List
from src.models.appliance import Appliance


def greedy_order(appliances: List[Appliance]) -> List[Appliance]:
  return sorted(
      appliances,
      key=lambda a: (
          -a.priority,
          a.deadline_min,
          -a.startup_watt,
          a.appliance_id,
      ),
  )