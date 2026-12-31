import onnxruntime as rt, numpy as np,time
opt=rt.SessionOptions()
opt.intra_op_num_threads=6
opt.inter_op_num_threads=1
opt.add_session_config_entry("session.intra_op.allow_spinning","0")
def model(name):
    sess=rt.InferenceSession('models/'+name+'.onnx',opt,providers=['CPUExecutionProvider'])
    if __name__=='__main__':print(name,[(a.name,a.shape) for a in sess.get_inputs()],[(a.name,a.shape) for a in sess.get_outputs()],flush=True)
    def predict(*args):
        return sess.run(None,{i.name:np.ascontiguousarray(a,dtype=np.float32) for i,a in zip(sess.get_inputs(),args)})
    return predict
motion=model('motion_extractor')
app=model('appearance_feature_extractor')
stitch=model('stitching_stitching')
eye=model('stitching_eye')
spade=model('warping_spade')
