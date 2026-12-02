<<<<<<< HEAD
#SCRATCHPAD
from WarframeAPI.WarframeAcquisition import WarframeAcquisition

acquisition = WarframeAcquisition()
         
acquisition.get_warframes()
all_frames = acquisition.warframes.keys()
        
tradable_frames = []

for frame in all_frames:
    print(acquisition.warframes[frame]['tradable'])
    if acquisition.warframes[frame]['tradable']:  
        tradable_frames.append(str(frame))

print(tradable_frames)


=======
#SCRATCHPAD
>>>>>>> refs/remotes/origin/main
