import json
def c(id,clip,t,x,h,top,title,hi,nm,cap,src): 
    w=h*9/16; return {"id":id,"clip":clip,"time":t,"crop":[x,top,x+w,top+h],"title":title,"title_highlights":hi,"title_names":nm,"caption":cap,"source":src}
items=[c("1_towel","t_cha.mp4",8.5,.2,.76,0,"차예련 얼굴을 다 가린 이 한 장\n이지혜가 결국 돌아온 이유",["돌아온 이유"],["차예련","이지혜"],"내 얼굴만 하잖아요","차장금 차예련"),
c("2_hummus","h_ko.mp4",11.0,.31,.74,0,"병아리콩 한 알씩 집어 먹는 고소영\n코스트코에서 꼭 사는 한 통",["꼭 사는 한 통"],["고소영"],"하나하나씩 먹고","고소영"),
c("3_oliveoil","o_cha.mp4",35.5,.34,.76,0,"차예련이 아침마다 소주잔에\n따라 마시는 것",["따라 마시는 것"],["차예련"],"100통은 먹었을걸","차장금 차예련")]
json.dump(items,open('concepts.json','w'),ensure_ascii=False,indent=1)
