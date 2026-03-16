clc;
clear;
close all;

addpath('C:\\femm42\\mfiles')

savepath;
openfemm();
newdocument(0);

arg_list = argv();
f = str2double(argv{1});
parallel = str2double(argv{3});
split = str2double(argv{17});
coreType =str2double(argv{2});

a = str2double(argv{5});
b = str2double(argv{6});
c = str2double(argv{7});
d = str2double(argv{8});
e = str2double(argv{9});

g = str2double(argv{10});
Turns = str2double(argv{4});
condW = str2double(argv{11});
condT = str2double(argv{12});
gapW = str2double(argv{13});
gapBcond = str2double(argv{14});
gapHC = (c - condW*Turns/2*parallel-parallel*(Turns/2-1)*gapBcond)/2;
gapHS = (c-condW*Turns-(Turns-1)*gapBcond)/2;

i1 = str2double(argv{15});
i2 = str2double(argv{16});
ro = 38.38;
acdc = str2double(argv{18});

condInParallelW = str2double(argv{20});
condInParallelT = str2double(argv{19});
filename = argv{21};
##msgbox(filename)

mi_probdef(f, 'millimeters', 'planar', 1e-8, d, -30, 0)
mi_addmaterial('copper', 1,1,0,0, ro, 0,0,1,0,0,0,0,0)
mi_addmaterial('core', 10000,10000,0,0,0,0,0,1,0,0,0,0,0)
mi_addmaterial('air', 1,1,0,0,0,0,0,1,0,0,0,0,0)

dynamicName = strcat('coil_', filename);

if acdc == 1
    mi_addcircprop('coil', i1, 1)
else
    mi_addcircprop('coil', i2, 1)
end


if coreType == 0

    mi_addblocklabel(b+a+a, a);
    mi_selectlabel(b+a+a, a);
    mi_setblockprop('air', 1, 0,0,0,0,0);
     % coretype series and airgap = 1
    if split == 1

        p = [0,0
            b,0
            0,a
            b,a
            -a,a
            b+a,a
            0, a+(c-g)/2
            -a, a+(c-g)/2
            b, a+(c-g)/2
            b+a, a+(c-g)/2];

        for i = 1:size(p,1)
            mi_addnode(p(i,1), p(i,2));
         end

        mi_addsegment(0,0,b,0);
        mi_addsegment(0,a,b,a);
        mi_addsegment(-a,a,-a,a+(c-g)/2);
        mi_addsegment(0,a,0,a+(c-g)/2);
        mi_addsegment(b,a,b,a+(c-g)/2);
        mi_addsegment(b+a,a,b+a,a+(c-g)/2);
        mi_addsegment(-a,a+(c-g)/2,0,a+(c-g)/2);
        mi_addsegment(b,a+(c-g)/2,b+a,a+(c-g)/2);
        mi_drawarc(-a,a,0,0,90,1);
        mi_drawarc(b,0,b+a,a,90,1);

        mi_addblocklabel(b/2,a/2);
        mi_selectlabel(b/2, a/2);
        mi_setblockprop('core',1,0,0,0,0,0)

        mi_selectrectangle(-a,a+(c-g)/2,b+a,0,4);
        mi_mirror2(-a-1, g/2+a+(c-g)/2, b+a+1,g/2+a+(c-g)/2,4);

        %conductor dimensions no of layers is 1

        pp = [gapW, a+gapHC
             gapW+condT*condInParallelT, a+gapHC
             gapW, a+gapHC+condW
             gapW+condT*condInParallelT, a+gapHC+condW
             -gapW-a, a+gapHC
             -gapW-condT*condInParallelT-a, a+gapHC
             -gapW-a, a+gapHC+condW
             -gapW-condT*condInParallelT-a, a+gapHC+condW];

        for i = 1:size(pp,1)
            mi_addnode(pp(i,1), pp(i,2));
        end
        mi_addsegment(gapW, a+gapHC,gapW+condT*condInParallelT, a+gapHC)
        mi_addsegment(gapW+condT*condInParallelT, a+gapHC,gapW+condT*condInParallelT, a+gapHC+condW)
        mi_addsegment(gapW, a+gapHC, gapW, a+gapHC+condW)
        mi_addsegment(gapW, a+gapHC+condW, gapW+condT*condInParallelT, a+gapHC+condW)
        mi_addsegment(-gapW-a,a+gapHC,-gapW-condT*condInParallelT-a,a+gapHC);
        mi_addsegment(-gapW-condT*condInParallelT-a,a+gapHC,-gapW-condT*condInParallelT-a,a+gapHC+condW)
        mi_addsegment(-gapW-a,a+gapHC,-gapW-a,a+gapHC+condW)
        mi_addsegment(-gapW-a,a+gapHC+condW,-gapW-condT-condInParallelT-a,a+gapHC+condW);

        mi_addblocklabel(gapW+condT/2,a+gapHC+condW/2);
        mi_selectlabel(gapW+condT/2,a+gapHC+condW/2);
        mi_setblockprop('copper',1,0,'coil',0,1,1);

        mi_selectrectangle(gapW,a+gapHC+condW,gapW+condT*condInParallelT,a+gapHC,4);
        mi_copytranslate2(0,condW+gapBcond,parallel*(Turns/2)-1,4);

        mi_addblocklabel(-a-gapW-condT/2,a+gapHC+condW/2);
        mi_selectlabel(-a-gapW-condT/2,a+gapHC+condW/2);
        mi_setblockprop('copper',1,0,'coil',0,1,-1);

        mi_selectrectangle(-gapW-a-condT*condInParallelT,a+gapHC+condW,-gapW-a,a+gapHC,4);
        mi_copytranslate2(0,condW+gapBcond,parallel*(Turns/2)-1,4);

        if parallel == 1

            m=condW*parallel*(Turns/2);
            n=gapBcond*parallel*((Turns/2)-1);
            q=sprintf('%.2f',a+gapHC+m+n);
            mi_selectrectangle(gapW,q,gapW+condT*condInParallelT,a+gapHC,4);
            mi_mirror2(b/2,0,b/2,1,4);

            mi_selectrectangle(-a-gapW-condT*condInParallelT,q,-gapW-a,a+gapHC,4);
            mi_mirror2(b/2,0,b/2,1,4);
        else
            mi_selectrectangle(-gapW-condT*condInParallelT-a,a+gapHC((parallel*Turns/2)-1)*gapBcond+(parallel*Turns/2)*condW, -gapW-a, a+gapHC,4);
            mi_mirror2((b-gapW-condT-a-gapW)/2, 0, (b-gapW-condT-a-gapW)/2,1,4);

            mi_selectrectangle(gapW,a+gapHC((parallel*Turns/2)-1)*gapBcond+(parallel*Turns/2)*condW, gapW+condT*condInParallelT, a+gapHC,4);
            mi_mirror2((2*gapW+condT+a+b)/2, 0, (2*gapW+condT+a+b)/2,1,4);
        end

    elseif split == 2

        p = [0,0
            b,0
            0,a
            b,a
            -a,a
            b+a,a
            0, a+(c-g)/3
            -a, a+(c-g)/3
            0, g/2+a+(c-g)/3
            -a, g/2+a+(c-g)/3
            b, a+(c-g)/3
            b+a, a+(c-g)/3
            b, g/2+a+(c-g)/3
            b+a, g/2+a+(c-g)/3];

        for i = 1:size(p,1)
            mi_addnode(p(i,1), p(i,2));
        end

        mi_addsegment(0,0,b,0);
        mi_addsegment(0,a,b,a);
        mi_addsegment(-a,a,-a,a+(c-g)/3);
        mi_addsegment(0,a,0,a+(c-g)/3);
        mi_addsegment(b,a,b,a+(c-g)/3);
        mi_addsegment(b+a,a,b+a,a+(c-g)/3);
        mi_addsegment(-a,a+(c-g)/3,0,a+(c-g)/3);
        mi_addsegment(b,a+(c-g)/3,b+a,a+(c-g)/3);
        mi_addsegment(-a,g/3+a+(c-g)/3,0,g/3+a+(c-g)/3);
        mi_addsegment(b,g/3+a+(c-g)/3,b+a,g/3+a+(c-g)/3);
        mi_drawarc(-a,a,0,0,90,1);
        mi_drawarc(b,0,b+a,a,90,1);

        mi_addblocklabel(b/2,a/2);
        mi_selectlabel(b/2, a/2);
        mi_setblockprop('core',1,0,0,0,0,0)

        mi_selectrectangle(-a,g/2+a+(c-g)/3,b+a,0,4);
        mi_mirror2(-a-1, g/2+a+(c-g)/3+(c-g)/6, b+a+1,g/2+a+(c-g)/3+(c-g)/6,4);

        p = [gapW, a+gapHC
             gapW+condT*condInParallelT, a+gapHC
             gapW, a+gapHC+condW
             gapW+condT*condInParallelT, a+gapHC+condW
             -gapW-a, a+gapHC
             -gapW-condT*condInParallelT-a, a+gapHC
             -gapW-a, a+gapHC+condW
             -gapW-condT*condInParallelT-a, a+gapHC+condW];

        for i = 1:size(p,1)
            mi_addnode(p(i,1), p(i,2));
        end
        mi_addsegment(gapW, a+gapHC,gapW+condT*condInParallelT, a+gapHC)
        mi_addsegment(gapW+condT*condInParallelT, a+gapHC,gapW+condT*condInParallelT, a+gapHC+condW)
        mi_addsegment(gapW, a+gapHC, gapW, a+gapHC+condW)
        mi_addsegment(gapW, a+gapHC+condW, gapW+condT*condInParallelT, a+gapHC+condW)
        mi_addsegment(-gapW-a,a+gapHC,-gapW-condT*condInParallelT-a,a+gapHC);
        mi_addsegment(-gapW-condT*condInParallelT-a,a+gapHC,-gapW-condT*condInParallelT-a,a+gapHC+condW)
        mi_addsegment(-gapW-a,a+gapHC,-gapW-a,a+gapHC+condW)
        mi_addsegment(-gapW-a,a+gapHC+condW,-gapW-condT-condInParallelT-a,a+gapHC+condW);

        mi_addblocklabel(gapW+condT/2,a+gapHC+condW/2);
        mi_selectlabel(gapW+condT/2,a+gapHC+condW/2);
        mi_setblockprop('copper',1,0,'coil',0,1,1);

        mi_selectrectangle(gapW,a+gapHC+condW,gapW+condT*condInParallelT,a+gapHC,4);
        mi_copytranslate2(0,condW+gapBcond,parallel*(Turns/2)-1,4);

        mi_addblocklabel(-a-gapW-condT/2,a+gapHC+condW/2);
        mi_selectlabel(-a-gapW-condT/2,a+gapHC+condW/2);
        mi_setblockprop('copper',1,0,'coil',0,1,-1);

        mi_selectrectangle(-gapW-a-condT*condInParallelT,a+gapHC+condW,-gapW-a,a+gapHC,4);
        mi_copytranslate2(0,condW*gapBcond,parallel*(Turns/2)-1,4);

        if parallel == 1
            m=condW*parallel*(Turns/2);
            n=gapBcond*parallel*((Turns/2)-1);
            q=sfprintf('%.2f',a+gapHC+m+n);
            mi_selectrectangle(gapW,q,gapW+condT*condInParallelT,a+gapHC,4);
            mi_mirror2(b/2,0,b/2,1,4);

            mi_selectrectangle(-a-gapW-condT*condInParallelT,q,-gapW-a,a+gapHC,4);
            mi_mirror2(b/2,0,b/2,1,4);
        else
            mi_selectrectangle(-gapW-condT*condInParallelT-a,a+gapHC((parallel*Turns/2)-1)*gapBcond+(parallel*Turns/2)*condW, -gapW-a, a+gapHC,4);
            mi_mirror2((b-gapW-condT-a-gapW)/2, 0, (b-gapW-condT-a-gapW)/2,1,4);

            mi_selectrectangle(gapW,a+gapHC((parallel*Turns/2)-1)*gapBcond+(parallel*Turns/2)*condW, gapW+condT*condInParallelT, a+gapHC,4);
            mi_mirror2((2*gapW+condT+a+b)/2, 0, (2*gapW+condT+a+b)/2,1,4);
        end
        mi_addsegment(-a,g/2+a+(c-g)/3,-a,g/2+a+2*(c-g)/3);
        mi_addsegment(0,g/2+a+(c-g)/3,0,g/2+a+2*((c-g)/3));
        mi_addsegment(b,g/2+a+(c-g)/3,b,g/2+a+2*((c-g)/3));
        mi_addsegment(b+a,g/2+a+(c-g)/3,b+a,g/2+a+2*((c-g)/3));

        mi_addblocklabel(-a/2,g/2+a+(c-g)/3+(c-g)/6);
        mi_selectlabel(-a/2,g/2+a+(c-g)/3+(c-g)/6);
        mi_setblockprop('core',1,0,0,0,0,0);

        mi_addblocklabel(b+a/2,g/2+a+(c-g)/3+(c-g)/6);
        mi_selectlabel(b+a/2,g/2+a+(c-g)/3+(c-g)/6);
        mi_setblockprop('core',1,0,0,0,0,0);

       end

        %boundary

        mi_drawarc(-a-e,a+c/2,b+a+e,a+c/2,180,1);
        mi_drawarc(b+a+e,a+c/2,-a-e,a+c/2,180,1);
        mi_addboundprop('Outer',0,0,0,0,0,0,0,0,0);
        mi_selectarcsegment(-a-e,a+c/2);
        mi_selectarcsegment(b/2,a+c/2+a+e);
        mi_setarcsegmentprop(0,'Outer',0,0);
        mi_clearselected();
    else
    %Shell type , series and airgap split%
        print("shell type")
    mi_addblocklabel(4*a+2*b,a);
    mi_selectlabel(4*a+2*b,a);
    mi_setblockprop('air',1,0,0,0,0,0);

    p = [0,0
         0,a
         b,a
         b,a+c
         0,a+c
         0,a+a+c
         -a,a+c
         -a,a
         0,a+(c-g)/2
         -a,a+(c-g)/2
         b,a+(c-g)/2
         0,g+a+(c-g)/2
         -a,g+a+(c-g)/2
         b,g+a+(c-g)/2];

    for i = 1:size(p,1)
        mi_addnode(p(i,1),p(i,2));
    end

    mi_addsegment(0,a,b,a);
    mi_addsegment(0,a+c,b,a+c);
     mi_addsegment(-a,a,-a,a+(c-g)/2);
    mi_addsegment(0,a,0,a+(c-g)/2);
    mi_addsegment(-a,a+c,-a,g+a+(c-g)/2);
    mi_addsegment(0,a+c,0,g+a+(c-g)/2);
    mi_addsegment(b,a+c,b,g+a+(c-g)/2);
    mi_addsegment(0,a+(c-g)/2,-a,a+(c-g)/2);
    mi_addsegment(0,g+a+(c-g)/2,-a,g+a+(c-g)/2);
    mi_addsegment(b,a+(c-g)/2,b,a);
    mi_addarc(-a,a,0,0,90,1);
    mi_addarc(0,a+a+c,-a,a+c,90,1);

    mi_addsegment((2*a+b)+gapW,a+gapHS,(2*a+b)+gapW+condT,a+gapHS);
    mi_addsegment((2*a+b)+gapW+condT,a+gapHS,(2*a+b)+gapW+condT,a+gapHS+condW);
    mi_addsegment((2*a+b)+gapW,a+gapHS,(2*a+b)+gapW,a+gapHS+condW);
    mi_addsegment((2*a+b)+gapW,a+gapHS+condW,(2*a+b)+gapW+condT,a+gapHS+condW);

    mi_selectrectangle((2*a+b)+gapW,a+gapHS+condW,(2*a+b)+gapW+condT,a+gapHS,4);
    mi_copytranslate2(0,condW+gapBcond,Turns,4);

    mi_selectrectangle(-a,a+a+c,b+a,0,4);
    mi_mirror2(b+a,a+c,b+a,0,4);

    mi_addsegment(0,a+c,2*b+2*a,a+c);
    mi_addsegment(0,0,2*b+2*a,0);
    mi_addsegment(b,a+(c-g)/2,b+2*a,a+g+(c-g)/2);
    mi_addsegment(b,g+a+(c-g)/2,b+2*a,g+(c-g)/2);

    mi_addblocklabel(a+b,a/2);
    mi_selectlabel(a+b,a/2);
    mi_setblockprop('core',1,0,0,0,0,0);

    mi_addblocklabel(a+b,a+c+a/2);
    mi_selectlabel(a+b,a+c+a/2);
    mi_setblockprop('core',1,0,0,0,0,0);

    p = [b-gapW,a+gapHS
         b-gapW-condT,a+gapHS
         b-gapW,a+gapHS+condW
         b-gapW-condT,a+gapHS+condW];

    for i = 1:size(p,1)
        mi_addnode(p(i,1),p(i,2));
    end

    mi_addsegment(b-gapW,a+gapHS,b-gapW-condT,a+gapHS);
    mi_addsegment(b-gapW-condT,a+gapHS,b-gapW-condT,a+gapHS+condW);
    mi_addsegment(b-gapW,a+gapHS,b-gapW,a+gapHS+condW);
    mi_addsegment(b-gapW,a+gapHS+condW,b-gapW-condT,a+gapHS+condW);

    mi_addblocklabel(b-gapW-condT/2,a+gapHS+condW/2);
    mi_selectlabel(b-gapW-condT/2,a+gapHS+condW/2);
    mi_setblockprop('copper',1,0,'coil',0,1,-1);

    mi_selectrectangle(b-gapW,a+gapHS+condW,b-gapW-condT,a+gapHS,4);
    mi_copytranslate2(0,condW+gapBcond,Turns-1,4);

    p = [2*a+b+gapW,a+gapHS
         2*a+b+gapW+condT,a+gapHS
         2*a+b+gapW,a+gapHS+condW
         2*a+b+gapW+condT,a+gapHS+condW];

    for i = 1:size(p,1)
        mi_addnode(p(i,1),p(i,2));
    end

    mi_addsegment(2*a+b+gapW,a+gapHS,2*a+b+gapW+condT,a+gapHS);
    mi_addsegment(2*a+b+gapW+condT,a+gapHS,2*a+b+gapW+condT,a+gapHS+condW);
    mi_addsegment(2*a+b+gapW,a+gapHS,2*a+b+gapW,a+gapHS+condW);
    mi_addsegment(2*a+b+gapW,a+gapHS+condW,2*a+b+gapW+condT,a+gapHS+condW);

    mi_addblocklabel(2*a+b+gapW+condT/2,a+gapHS+condW/2);
    mi_selectlabel(2*a+b+gapW+condT/2,a+gapHS+condW/2);
    mi_setblockprop('copper',1,0,'coil',0,1,1);

    mi_selectrectangle(2*a+b+gapW,a+gapHS+condW,2*a+b+gapW+condT,a+gapHS,4);
    mi_copytranslate2(0,condW+gapBcond,Turns-1,4);

    %boundary
    mi_drawarc(-2*e+a+b,a+c/2,2*e+a+b,a+c/2,180,1);
    mi_drawarc(2*e+a+b,a+c/2,-2*e+a+b,a+c/2,180,1);
    mi_addboundprop('Outer',0,0,0,0,0,0,0,0,0);
    mi_selectarcsegment(-2*e+a+b,a+c/2);
    mi_selectarcsegment(a+b,a+c/2+2*e);
    mi_setarcsegmentprop(0,'Outer',0,0);
    mi_clearselected();
    end
    mi_saveas(sprintf('C://Users//Himaja//Documents//femm//%s', filename));
    mi_zoomnatural();
    mi_saveas('debug_geometry.fem');

    mi_createmesh();

    mi_analyse();

    mi_loadsolution();
    circuit_properties=mo_getcircuitproperties('coil');
    mo_groupselectblock(1);
    loss=abs(mo_blockintegral(6));
    I=real(circuit_properties(1));
    V=real(circuit_properties(2));
    phi=real(circuit_properties(3));
    disp([I,V,phi,loss]);
    closefemm();

