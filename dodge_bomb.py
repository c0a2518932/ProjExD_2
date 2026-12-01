import os
import sys
import time
from random import randint
import pygame as pg

WIDTH, HEIGHT = 1100, 650
os.chdir(os.path.dirname(os.path.abspath(__file__)))

def check_bound(obj_rct:pg.Rect) -> tuple[bool]:
    """
        引数：こうかとんRect or 爆弾Rect 
        戻り値：横方向・縦方向の真理値タプル（True：画面内/False：画面外）
        Rectオブジェクトのleft, right, top, bottomの値から画面内・外を判断する
    """
    return ((obj_rct.left > 0) and (WIDTH >=  obj_rct.right),(obj_rct.top > 0 ) and (HEIGHT >= obj_rct.bottom))

def gameover(screen:pg.Surface) -> None:
    """
        引数:diplayのSurface
        ゲームオーバー画面の実装
    """
    over = pg.Surface((WIDTH,HEIGHT))
    over.set_alpha(100)#背景の生成

    over_mess = pg.font.Font(None,100)
    txt = over_mess.render("game over",True,(255,255,255))
    txt_rec = txt.get_rect()
    txt_rec.center = [int(WIDTH/2),int(HEIGHT/2)-40]
    screen.blit(txt,txt_rec)#出力文字の生成

    kouka = pg.image.load("fig/2.png")
    kouka = pg.transform.flip(kouka,True,False)
    screen.blit(kouka,(txt_rec.left -50,txt_rec[1]))
    screen.blit(kouka,(txt_rec.right,txt_rec[1]))
    screen.blit(over,[0,0])#文字の両隣へのこうかとんの生成

    pg.display.update()
    time.sleep(5)

def init_bb_imgs() -> tuple[list[pg.Surface],list[int]]:
    """
        時間経過での爆弾移動速度、爆弾の大きさの変更を行う関数
    """
    imagine = []
    bb_accs = [1+(a*0.25) for a in range(1,11)]#移動速度変化率の設定

    for i in range(1,11):#画像の大きさの変化率を設定
        bb_img = pg.Surface((20*i,20*i))
        pg.draw.circle(bb_img,(255,0,0),(10*i,10*i),10*i)
        imagine.append(bb_img)
    return imagine,bb_accs

def get_kk_imgs() -> dict[tuple[int],pg.Surface]:
    """
        こうかとんが移動の向きに応じて向く方向を変える関数
    """
    imager = pg.image.load("fig/3.png")
    imager_r = pg.transform.flip(imager,True,False)#画像の準備

    kk_dict = {
        (0,0):pg.transform.rotozoom(imager,0,1),
        (-5,0):pg.transform.rotozoom(imager,0,1),
        (-5,-5):pg.transform.rotozoom(imager,-45,1),
        (0,-5):pg.transform.rotozoom(imager,-90,1),
        (5,-5):pg.transform.rotozoom(imager_r,45,1),
        (5,0):pg.transform.rotozoom(imager_r,0,1),
        (5,5):pg.transform.rotozoom(imager_r,-45,1),
        (0,5):pg.transform.rotozoom(imager_r,-90,1),
        (-5,5):pg.transform.rotozoom(imager,45,1),
    }
    return kk_dict

def main():
    pg.display.set_caption("逃げろ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    bg_img = pg.image.load("fig/pg_bg.jpg")    
    kk_img = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9)
    kk_rct = kk_img.get_rect()
    kk_rct.center = 600, 200

    bb_img = pg.Surface((20,20))#爆弾作成
    pg.draw.circle(bb_img,(255,0,0),(10,10),10)#爆弾の見た目
    bb_rct = bb_img.get_rect()

    bb_img2 = bb_img.copy()#2つ目の爆弾を生成
    bb_rct2 = bb_img2.get_rect()
    bb_rct.center = (randint(100,600),randint(100,400))#爆弾初期位置
    bb_rct2.center = (randint(200,400),randint(0,100))#爆弾2初期位置

    clock = pg.time.Clock()
    tmr = 0
    bb_mv = [5,5]#爆弾の移動値(ループで定義すると動かなくなるためループ外で指定している)
    bb_mv2 = [4,2]

    bigger,acc = init_bb_imgs()#時間経過での変化のリストの作成
    dil_dict = get_kk_imgs()#向きに関する辞書を生成

    while True:
        bb_img.set_colorkey((0,0,0))#描画外部分の透過
        for event in pg.event.get():
            if event.type == pg.QUIT: 
                return
        screen.blit(bg_img, [0, 0]) 
        DELTA = {pg.K_UP:(0,-5),pg.K_DOWN:(0,5),pg.K_LEFT:(-5,0),pg.K_RIGHT:(5,0)}
        key_lst = pg.key.get_pressed()
        sum_mv = [0, 0]

        for key in DELTA:#こうかとんの移動
            if key_lst[key]:
                sum_mv[0] += DELTA[key][0]#こうかとん横移動
                sum_mv[1] += DELTA[key][1]#こうかとん縦移動
        kk_rct.move_ip(sum_mv)
        if not(check_bound(kk_rct)[0]) or not(check_bound(kk_rct)[1]):#こうかとんが画面外に行く場合
            kk_rct.move_ip([-sum_mv[0],-sum_mv[1]])

        bb_rct.move_ip(bb_mv)#爆弾移動
        if not(check_bound(bb_rct)[0]):#爆弾の横方向の判定
            bb_mv[0] *= -1
            while(not(check_bound(bb_rct)[0])):
                bb_rct.move_ip(bb_mv)
        if not(check_bound(bb_rct)[1]):#爆弾の縦方向の判定
            bb_mv[1] *= -1
            while(not(check_bound(bb_rct))):
                bb_rct.move_ip(bb_mv)

        bb_rct2.move_ip(bb_mv2)#爆弾2移動
        if not(check_bound(bb_rct2)[0]):#爆弾2の横方向の判定
            bb_mv2[0] *= -1
            while(not(check_bound(bb_rct)[0])):
                bb_rct2.move_ip(bb_mv2)
        if not(check_bound(bb_rct2)[1]):#爆弾2の縦方向の判定
            bb_mv2[1] *= -1
            while(not(check_bound(bb_rct))):
                bb_rct2.move_ip(bb_mv2)

        screen.blit(dil_dict[tuple(sum_mv)], kk_rct)
        screen.blit(bb_img, bb_rct)
        screen.blit(bb_img2,bb_rct2)
        if kk_rct.colliderect(bb_rct) or kk_rct.colliderect(bb_rct2):#こうかとんと爆弾がぶつかった場合
            break
        pg.display.update()
        tmr += 1

        if tmr % 500 == 0:#時間変化での加速度・画像サイズ変更
            bb_mv[0] *= acc[min(tmr//500,9)]
            bb_img = bigger[min(tmr//500,9)]
            bb_rct.width = bb_img.get_rect().width
            bb_rct.height = bb_img.get_rect().height

            bb_mv2[0] *= acc[min(tmr//500,9)]
            bb_mv2[1] *= acc[min(tmr//500,9)]
            bb_img2 = bigger[min(tmr//500,9)]
            bb_rct2.width = bb_img2.get_rect().width
            bb_rct2.height = bb_img2.get_rect().height

        clock.tick(50)
    gameover(screen)#ゲームオーバー画面の出力

if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()
