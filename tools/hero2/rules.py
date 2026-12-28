nav=(px[:,2]-px[:,0]>22)
def mv(m,q):lab[m]=g(q)
mv((lab==g('pelvis'))&(ax>.036)&(ax<.108)&(y<.093)&((fz>-.045)|(ax<.088)),'thigh')
mv((lab==g('thigh'))&(y<-.087)&(fz<.004),'shin')
mv((lab==g('shin'))&(y<-.358)&(fz<-.036),'foot')
ant=(lab==g('head'))&(ax>.056-.6*np.clip(y-.44,0,1))&(y>.425);lab[ant]=-1
