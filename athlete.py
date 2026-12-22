from geometry import *
sides=(-1,1)

class Athlete:
    """A pose: hip, torso axes, and joint targets for the limbs, in metres. human.py puts the skinned body on it."""
    def __init__(self,hip,up=Y,front=X):
        self.hip=hip
        self.u=unit(up)
        self.z=unit(np.cross(front,self.u))
        self.f=np.cross(self.u,self.z)
        self.neck=hip+self.u*.538
        self.gaze=self.u
        self.support={}
        self.turn=0
        self.legs={}
        self.arms={}
    def H(self,s):return self.hip+self.z*s*.101
    def S(self,s):return self.neck+self.z*s*.192
    def leg(self,s,ankle,knee=None,d=None):
        if knee is None:knee=ik(self.H(s),ankle,self.f)
        self.legs[s]=knee,ankle,self.f if d is None else d
    def arm(self,s,palm,elbow=None,bend=None):
        if elbow is None:elbow=ik(self.S(s),palm,-self.f if bend is None else bend,.312,.334)
        self.arms[s]=elbow,palm
