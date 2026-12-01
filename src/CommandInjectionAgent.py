import os
import random
import sys
from datetime import datetime
from time import sleep

from ics_sim.Device import HMI
from Configs import TAG, Controllers
import Configs


class CommandInjectionAgent(HMI):
    def __init__(self, name, period, destination):
        super().__init__(name, TAG.TAG_LIST, Controllers.PLCs, period)
        self.destination = destination

    def _before_start(self):
        self._set_clear_scr(False)
        self.time = datetime.now().timestamp()
        self.period = 0

    def _logic(self):
        if datetime.now().timestamp() > self.time + self.period:
            value = int(self._receive(self.destination))
            if value == 1:
                value = 0
            elif value == 0:
                value = 1

            self._send(self.destination, value)
            # FIX: used an undefined/empty global 'destinations'; log the real tag.
            # This line goes to log-command-injection.txt: one ground-truth row per write.
            now = datetime.now()
            print('INJECT,{},{},{},{}'.format(now.timestamp(), now, self.destination, value), flush=True)
            self.period = random.randint(2, 8)
            self.time = datetime.now().timestamp()


if __name__ == '__main__':
    # usage: python3 CommandInjectionAgent.py <seconds>
    # INJECTION_TARGETS env var: comma list of 'input', 'output', 'conveyor' (default: all three)
    period = int(sys.argv[1]) if len(sys.argv) > 1 else 300

    targets = {
        'input': ('AgentInputValve', Configs.TAG.TAG_TANK_INPUT_VALVE_STATUS),
        'output': ('AgentOutputValve', Configs.TAG.TAG_TANK_OUTPUT_VALVE_STATUS),
        'conveyor': ('AgentConveyorBelt', Configs.TAG.TAG_CONVEYOR_BELT_ENGINE_STATUS),
    }
    chosen = os.environ.get('INJECTION_TARGETS', 'input,output,conveyor').split(',')

    attacker_list = [CommandInjectionAgent(targets[t][0], 1, targets[t][1])
                     for t in (c.strip() for c in chosen) if t in targets]
    print('START,{},{},{}'.format(datetime.now().timestamp(), period, '+'.join(chosen)), flush=True)

    for attacker in attacker_list:
        attacker.start()

    sleep(period)

    for attacker in attacker_list:
        attacker.stop()
    print('END,{}'.format(datetime.now().timestamp()), flush=True)
