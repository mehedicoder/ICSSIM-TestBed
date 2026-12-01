import logging
import os
import sys
import time
import random

from ics_sim.Device import HMI
from Configs import TAG, Controllers


class HMI3(HMI):
    def __init__(self):
        super().__init__('HMI3', TAG.TAG_LIST, Controllers.PLCs)


    def _before_start(self):
        HMI._before_start(self)

        # FIX: HMI3 used to block on this prompt until someone typed 'y', so during
        # unattended captures it sent nothing. It now starts automatically;
        # set ICSSIM_INTERACTIVE=1 to restore the prompt.
        while os.environ.get('ICSSIM_INTERACTIVE') == '1':
            response = input("Do you want to start auto manipulation of factory setting? \n").lower()
            if response in ('y', 'yes'):
                break
        self._set_clear_scr(False)
        self.random_values = [["TANK LEVEL MIN" , 1 , 4.5] ,["TANK LEVEL MAX" , 5.5 , 9],["BOTTLE LEVEL MAX" , 1 , 1.9]]
        print('HMI3 auto operator started at {}'.format(time.time()), flush=True)

    def _display(self):
        n = random.randint(5, 20)
        print("Sleep for {} seconds \n".format(n))
        time.sleep(n)


    def _operate(self):
        try:
            choice = self.__get_choice()
            input1, input2 = choice
            if input1 == 1:
                self._send(TAG.TAG_TANK_LEVEL_MIN, input2)

            elif input1 == 2:
                self._send(TAG.TAG_TANK_LEVEL_MAX, input2)

            elif input1 == 3:
                self._send(TAG.TAG_BOTTLE_LEVEL_MAX, input2)

        except ValueError as e:
            self.report(e.__str__())
        except Exception as e:
            self.report('The input is invalid' + e.__str__())

        # timestamped, so benign writes can be checked later with: docker logs hmi3 | findstr OPERATOR
        print('OPERATOR,{},HMI3,{},{}'.format(time.time(), self.random_values[input1-1][0], input2), flush=True)

    def __get_choice(self):
        input1 = random.randint(1, len(self.random_values))
        print(self.random_values)
        print(input1)
        input2 = random.uniform(self.random_values[input1-1][1] , self.random_values[input1-1][2])
        print (input2)
        return input1, input2



if __name__ == '__main__':
    hmi3= HMI3()
    hmi3.start()