module ble_core (bias_sh,
    clk,
    dco_en,
    fdiv8,
    lock_o,
    mon_en,
    mon_o,
    pa_en,
    rst_n,
    spi_csn,
    spi_miso,
    spi_mosi,
    spi_sclk,
    sw0_en,
    sw1_en,
    tap_en,
    trig_a,
    tx_o,
    wireless_a,
    coarse,
    f_a,
    fine,
    fine_th,
    ft_a,
    mod_code,
    mod_th,
    pa_dac,
    pcfg_a,
    tap_dac);
 output bias_sh;
 input clk;
 output dco_en;
 input fdiv8;
 output lock_o;
 output mon_en;
 output mon_o;
 output pa_en;
 input rst_n;
 input spi_csn;
 output spi_miso;
 input spi_mosi;
 input spi_sclk;
 output sw0_en;
 output sw1_en;
 output tap_en;
 input trig_a;
 output tx_o;
 input wireless_a;
 output [5:0] coarse;
 output [4:0] f_a;
 output [8:0] fine;
 output [14:0] fine_th;
 output [14:0] ft_a;
 output [4:0] mod_code;
 output [21:0] mod_th;
 output [4:0] pa_dac;
 input [8:0] pcfg_a;
 output [4:0] tap_dac;

 wire _0000_;
 wire _0001_;
 wire _0002_;
 wire _0003_;
 wire _0004_;
 wire _0005_;
 wire _0006_;
 wire _0007_;
 wire _0008_;
 wire _0009_;
 wire _0010_;
 wire _0011_;
 wire _0012_;
 wire _0013_;
 wire _0014_;
 wire _0015_;
 wire clknet_leaf_0_clk;
 wire _0017_;
 wire _0018_;
 wire _0019_;
 wire _0020_;
 wire _0021_;
 wire _0022_;
 wire _0023_;
 wire _0024_;
 wire _0025_;
 wire _0026_;
 wire _0027_;
 wire _0028_;
 wire _0029_;
 wire _0030_;
 wire _0031_;
 wire _0032_;
 wire _0033_;
 wire _0034_;
 wire _0035_;
 wire _0036_;
 wire _0037_;
 wire _0038_;
 wire _0039_;
 wire _0040_;
 wire _0041_;
 wire _0042_;
 wire _0043_;
 wire _0044_;
 wire _0045_;
 wire _0046_;
 wire _0047_;
 wire _0048_;
 wire _0049_;
 wire _0050_;
 wire _0051_;
 wire _0052_;
 wire _0053_;
 wire _0054_;
 wire _0055_;
 wire _0056_;
 wire _0057_;
 wire _0058_;
 wire _0059_;
 wire _0060_;
 wire _0061_;
 wire _0062_;
 wire _0063_;
 wire _0064_;
 wire _0065_;
 wire _0066_;
 wire _0067_;
 wire _0068_;
 wire _0069_;
 wire _0070_;
 wire _0071_;
 wire _0072_;
 wire _0073_;
 wire _0074_;
 wire _0075_;
 wire _0076_;
 wire _0077_;
 wire _0078_;
 wire _0079_;
 wire _0080_;
 wire _0081_;
 wire _0082_;
 wire _0083_;
 wire _0084_;
 wire _0085_;
 wire _0086_;
 wire _0087_;
 wire _0088_;
 wire _0089_;
 wire _0090_;
 wire _0091_;
 wire _0092_;
 wire _0093_;
 wire _0094_;
 wire _0095_;
 wire _0096_;
 wire _0097_;
 wire _0098_;
 wire _0099_;
 wire _0100_;
 wire _0101_;
 wire _0102_;
 wire _0103_;
 wire _0104_;
 wire _0105_;
 wire _0106_;
 wire _0107_;
 wire _0108_;
 wire _0109_;
 wire _0110_;
 wire _0111_;
 wire _0112_;
 wire _0113_;
 wire _0114_;
 wire _0115_;
 wire _0116_;
 wire _0117_;
 wire _0118_;
 wire _0119_;
 wire _0120_;
 wire _0121_;
 wire _0122_;
 wire _0123_;
 wire _0124_;
 wire _0125_;
 wire _0126_;
 wire _0127_;
 wire _0128_;
 wire _0129_;
 wire _0130_;
 wire _0131_;
 wire _0132_;
 wire _0133_;
 wire _0134_;
 wire _0135_;
 wire _0136_;
 wire _0137_;
 wire _0138_;
 wire _0139_;
 wire _0140_;
 wire _0141_;
 wire _0142_;
 wire _0143_;
 wire _0144_;
 wire _0145_;
 wire _0146_;
 wire _0147_;
 wire _0148_;
 wire _0149_;
 wire _0150_;
 wire _0151_;
 wire _0152_;
 wire _0153_;
 wire _0154_;
 wire _0155_;
 wire _0156_;
 wire _0157_;
 wire _0158_;
 wire _0159_;
 wire _0160_;
 wire _0161_;
 wire _0162_;
 wire _0163_;
 wire _0164_;
 wire _0165_;
 wire _0166_;
 wire _0167_;
 wire _0168_;
 wire _0169_;
 wire _0170_;
 wire _0171_;
 wire _0172_;
 wire _0173_;
 wire _0174_;
 wire _0175_;
 wire _0176_;
 wire _0177_;
 wire _0178_;
 wire _0179_;
 wire _0180_;
 wire _0181_;
 wire _0182_;
 wire _0183_;
 wire _0184_;
 wire _0185_;
 wire _0186_;
 wire _0187_;
 wire _0188_;
 wire _0189_;
 wire _0190_;
 wire _0191_;
 wire _0192_;
 wire _0193_;
 wire _0194_;
 wire _0195_;
 wire _0196_;
 wire _0197_;
 wire _0198_;
 wire _0199_;
 wire _0200_;
 wire _0201_;
 wire _0202_;
 wire _0203_;
 wire _0204_;
 wire _0205_;
 wire _0206_;
 wire _0207_;
 wire _0208_;
 wire _0209_;
 wire _0210_;
 wire _0211_;
 wire _0212_;
 wire _0213_;
 wire _0214_;
 wire _0215_;
 wire _0216_;
 wire _0217_;
 wire _0218_;
 wire _0219_;
 wire _0220_;
 wire _0221_;
 wire _0222_;
 wire _0223_;
 wire _0224_;
 wire _0225_;
 wire _0226_;
 wire _0227_;
 wire _0228_;
 wire _0229_;
 wire _0230_;
 wire _0231_;
 wire _0232_;
 wire _0233_;
 wire _0234_;
 wire _0235_;
 wire _0236_;
 wire _0237_;
 wire _0238_;
 wire _0239_;
 wire _0240_;
 wire _0241_;
 wire _0242_;
 wire _0243_;
 wire _0244_;
 wire _0245_;
 wire _0246_;
 wire _0247_;
 wire _0248_;
 wire _0249_;
 wire _0250_;
 wire _0251_;
 wire _0252_;
 wire _0253_;
 wire _0254_;
 wire _0255_;
 wire _0256_;
 wire _0257_;
 wire _0258_;
 wire _0259_;
 wire _0260_;
 wire _0261_;
 wire _0262_;
 wire _0263_;
 wire _0264_;
 wire _0265_;
 wire _0266_;
 wire _0267_;
 wire _0268_;
 wire _0269_;
 wire _0270_;
 wire _0271_;
 wire _0272_;
 wire _0273_;
 wire _0274_;
 wire _0275_;
 wire _0276_;
 wire _0277_;
 wire _0278_;
 wire _0279_;
 wire _0280_;
 wire _0281_;
 wire _0282_;
 wire _0283_;
 wire _0284_;
 wire _0285_;
 wire _0286_;
 wire _0287_;
 wire _0288_;
 wire _0289_;
 wire _0290_;
 wire _0291_;
 wire _0292_;
 wire _0293_;
 wire _0294_;
 wire _0295_;
 wire _0296_;
 wire _0297_;
 wire _0298_;
 wire _0299_;
 wire _0300_;
 wire _0301_;
 wire _0302_;
 wire _0303_;
 wire _0304_;
 wire _0305_;
 wire _0306_;
 wire _0307_;
 wire _0308_;
 wire _0309_;
 wire _0310_;
 wire _0311_;
 wire _0312_;
 wire _0313_;
 wire _0314_;
 wire _0315_;
 wire _0316_;
 wire _0317_;
 wire _0318_;
 wire _0319_;
 wire _0320_;
 wire _0321_;
 wire _0322_;
 wire _0323_;
 wire _0324_;
 wire _0325_;
 wire _0326_;
 wire _0327_;
 wire _0328_;
 wire _0329_;
 wire _0330_;
 wire _0331_;
 wire _0332_;
 wire _0333_;
 wire _0334_;
 wire _0335_;
 wire _0336_;
 wire _0337_;
 wire _0338_;
 wire _0339_;
 wire _0340_;
 wire _0341_;
 wire _0342_;
 wire _0343_;
 wire _0344_;
 wire _0345_;
 wire _0346_;
 wire _0347_;
 wire _0348_;
 wire _0349_;
 wire _0350_;
 wire _0351_;
 wire _0352_;
 wire _0353_;
 wire _0354_;
 wire _0355_;
 wire _0356_;
 wire _0357_;
 wire _0358_;
 wire _0359_;
 wire _0360_;
 wire _0361_;
 wire _0362_;
 wire _0363_;
 wire _0364_;
 wire _0365_;
 wire _0366_;
 wire _0367_;
 wire _0368_;
 wire _0369_;
 wire _0370_;
 wire _0371_;
 wire _0372_;
 wire _0373_;
 wire _0374_;
 wire _0375_;
 wire _0376_;
 wire _0377_;
 wire _0378_;
 wire _0379_;
 wire _0380_;
 wire _0381_;
 wire _0382_;
 wire _0383_;
 wire _0384_;
 wire _0385_;
 wire _0386_;
 wire _0387_;
 wire _0388_;
 wire _0389_;
 wire _0390_;
 wire _0391_;
 wire _0392_;
 wire _0393_;
 wire _0394_;
 wire _0395_;
 wire _0396_;
 wire _0397_;
 wire _0398_;
 wire _0399_;
 wire _0400_;
 wire _0401_;
 wire _0402_;
 wire _0403_;
 wire _0404_;
 wire _0405_;
 wire _0406_;
 wire _0407_;
 wire _0408_;
 wire _0409_;
 wire _0410_;
 wire _0411_;
 wire _0412_;
 wire _0413_;
 wire _0414_;
 wire _0415_;
 wire _0416_;
 wire _0417_;
 wire _0418_;
 wire _0419_;
 wire _0420_;
 wire _0421_;
 wire _0422_;
 wire _0423_;
 wire _0424_;
 wire _0425_;
 wire _0426_;
 wire _0427_;
 wire _0428_;
 wire _0429_;
 wire _0430_;
 wire _0431_;
 wire _0432_;
 wire _0433_;
 wire _0434_;
 wire _0435_;
 wire _0436_;
 wire _0437_;
 wire _0438_;
 wire _0439_;
 wire _0440_;
 wire _0441_;
 wire _0442_;
 wire _0443_;
 wire _0444_;
 wire _0445_;
 wire _0446_;
 wire _0447_;
 wire _0448_;
 wire _0449_;
 wire _0450_;
 wire _0451_;
 wire _0452_;
 wire _0453_;
 wire _0454_;
 wire _0455_;
 wire _0456_;
 wire _0457_;
 wire _0458_;
 wire _0459_;
 wire _0460_;
 wire _0461_;
 wire _0462_;
 wire _0463_;
 wire _0464_;
 wire _0465_;
 wire _0466_;
 wire _0467_;
 wire _0468_;
 wire _0469_;
 wire _0470_;
 wire _0471_;
 wire _0472_;
 wire _0473_;
 wire _0474_;
 wire _0475_;
 wire _0476_;
 wire _0477_;
 wire _0478_;
 wire _0479_;
 wire _0480_;
 wire _0481_;
 wire _0482_;
 wire _0483_;
 wire _0484_;
 wire _0485_;
 wire _0486_;
 wire _0487_;
 wire _0488_;
 wire _0489_;
 wire _0490_;
 wire _0491_;
 wire _0492_;
 wire _0493_;
 wire _0494_;
 wire _0495_;
 wire _0496_;
 wire _0497_;
 wire _0498_;
 wire _0499_;
 wire _0500_;
 wire _0501_;
 wire _0502_;
 wire _0503_;
 wire _0504_;
 wire _0505_;
 wire _0506_;
 wire _0507_;
 wire _0508_;
 wire _0509_;
 wire _0510_;
 wire _0511_;
 wire _0512_;
 wire _0513_;
 wire _0514_;
 wire _0515_;
 wire _0516_;
 wire _0517_;
 wire _0518_;
 wire _0519_;
 wire _0520_;
 wire _0521_;
 wire _0522_;
 wire _0523_;
 wire _0524_;
 wire _0525_;
 wire _0526_;
 wire _0527_;
 wire _0528_;
 wire _0529_;
 wire _0530_;
 wire _0531_;
 wire _0532_;
 wire _0533_;
 wire _0534_;
 wire _0535_;
 wire _0536_;
 wire _0537_;
 wire _0538_;
 wire _0539_;
 wire _0540_;
 wire _0541_;
 wire _0542_;
 wire _0543_;
 wire _0544_;
 wire _0545_;
 wire _0546_;
 wire _0547_;
 wire _0548_;
 wire _0549_;
 wire _0550_;
 wire _0551_;
 wire _0552_;
 wire _0553_;
 wire _0554_;
 wire _0555_;
 wire _0556_;
 wire _0557_;
 wire _0558_;
 wire _0559_;
 wire _0560_;
 wire _0561_;
 wire _0562_;
 wire _0563_;
 wire _0564_;
 wire _0565_;
 wire _0566_;
 wire _0567_;
 wire _0568_;
 wire _0569_;
 wire _0570_;
 wire _0571_;
 wire _0572_;
 wire _0573_;
 wire _0574_;
 wire _0575_;
 wire _0576_;
 wire _0577_;
 wire _0578_;
 wire _0579_;
 wire _0580_;
 wire _0581_;
 wire _0582_;
 wire _0583_;
 wire _0584_;
 wire _0585_;
 wire _0586_;
 wire _0587_;
 wire _0588_;
 wire _0589_;
 wire _0590_;
 wire _0591_;
 wire _0592_;
 wire _0593_;
 wire _0594_;
 wire _0595_;
 wire _0596_;
 wire _0597_;
 wire _0598_;
 wire _0599_;
 wire _0600_;
 wire _0601_;
 wire _0602_;
 wire _0603_;
 wire _0604_;
 wire _0605_;
 wire _0606_;
 wire _0607_;
 wire _0608_;
 wire _0609_;
 wire _0610_;
 wire _0611_;
 wire _0612_;
 wire _0613_;
 wire _0614_;
 wire _0615_;
 wire _0616_;
 wire _0617_;
 wire _0618_;
 wire _0619_;
 wire _0620_;
 wire _0621_;
 wire _0622_;
 wire _0623_;
 wire _0624_;
 wire _0625_;
 wire _0626_;
 wire _0627_;
 wire _0628_;
 wire _0629_;
 wire _0630_;
 wire _0631_;
 wire _0632_;
 wire _0633_;
 wire _0634_;
 wire _0635_;
 wire _0636_;
 wire _0637_;
 wire _0638_;
 wire _0639_;
 wire _0640_;
 wire _0641_;
 wire _0642_;
 wire _0643_;
 wire _0644_;
 wire _0645_;
 wire _0646_;
 wire _0647_;
 wire _0648_;
 wire _0649_;
 wire _0650_;
 wire _0651_;
 wire _0652_;
 wire _0653_;
 wire _0654_;
 wire _0655_;
 wire _0656_;
 wire _0657_;
 wire _0658_;
 wire _0659_;
 wire _0660_;
 wire _0661_;
 wire _0662_;
 wire _0663_;
 wire _0664_;
 wire _0665_;
 wire _0666_;
 wire _0667_;
 wire _0668_;
 wire _0669_;
 wire _0670_;
 wire _0671_;
 wire _0672_;
 wire _0673_;
 wire _0674_;
 wire _0675_;
 wire _0676_;
 wire _0677_;
 wire _0678_;
 wire _0679_;
 wire _0680_;
 wire _0681_;
 wire _0682_;
 wire _0683_;
 wire _0684_;
 wire _0685_;
 wire _0686_;
 wire _0687_;
 wire _0688_;
 wire _0689_;
 wire _0690_;
 wire _0691_;
 wire _0692_;
 wire _0693_;
 wire _0694_;
 wire _0695_;
 wire _0696_;
 wire _0697_;
 wire _0698_;
 wire _0699_;
 wire _0700_;
 wire _0701_;
 wire _0702_;
 wire _0703_;
 wire _0704_;
 wire _0705_;
 wire _0706_;
 wire _0707_;
 wire _0708_;
 wire _0709_;
 wire _0710_;
 wire _0711_;
 wire _0712_;
 wire _0713_;
 wire _0714_;
 wire _0715_;
 wire _0716_;
 wire _0717_;
 wire _0718_;
 wire _0719_;
 wire _0720_;
 wire _0721_;
 wire _0722_;
 wire _0723_;
 wire _0724_;
 wire _0725_;
 wire _0726_;
 wire _0727_;
 wire _0728_;
 wire _0729_;
 wire _0730_;
 wire _0731_;
 wire _0732_;
 wire _0733_;
 wire _0734_;
 wire _0735_;
 wire _0736_;
 wire _0737_;
 wire _0738_;
 wire _0739_;
 wire _0740_;
 wire _0741_;
 wire _0742_;
 wire _0743_;
 wire _0744_;
 wire _0745_;
 wire _0746_;
 wire _0747_;
 wire _0748_;
 wire _0749_;
 wire _0750_;
 wire _0751_;
 wire _0752_;
 wire _0753_;
 wire _0754_;
 wire _0755_;
 wire _0756_;
 wire _0757_;
 wire _0758_;
 wire _0759_;
 wire _0760_;
 wire _0761_;
 wire _0762_;
 wire _0763_;
 wire _0764_;
 wire _0765_;
 wire _0766_;
 wire _0767_;
 wire _0768_;
 wire _0769_;
 wire _0770_;
 wire _0771_;
 wire _0772_;
 wire _0773_;
 wire _0774_;
 wire _0775_;
 wire _0776_;
 wire _0777_;
 wire _0778_;
 wire _0779_;
 wire _0780_;
 wire _0781_;
 wire _0782_;
 wire _0783_;
 wire _0784_;
 wire _0785_;
 wire _0786_;
 wire _0787_;
 wire _0788_;
 wire _0789_;
 wire _0790_;
 wire _0791_;
 wire _0792_;
 wire _0793_;
 wire _0794_;
 wire _0795_;
 wire _0796_;
 wire _0797_;
 wire _0798_;
 wire _0799_;
 wire _0800_;
 wire _0801_;
 wire _0802_;
 wire _0803_;
 wire _0804_;
 wire _0805_;
 wire _0806_;
 wire _0807_;
 wire _0808_;
 wire _0809_;
 wire _0810_;
 wire _0811_;
 wire _0812_;
 wire _0813_;
 wire _0814_;
 wire _0815_;
 wire _0816_;
 wire _0817_;
 wire _0818_;
 wire _0819_;
 wire _0820_;
 wire _0821_;
 wire _0822_;
 wire _0823_;
 wire _0824_;
 wire _0825_;
 wire _0826_;
 wire _0827_;
 wire _0828_;
 wire _0829_;
 wire _0830_;
 wire _0831_;
 wire _0832_;
 wire _0833_;
 wire _0834_;
 wire _0835_;
 wire _0836_;
 wire _0837_;
 wire _0838_;
 wire _0839_;
 wire _0840_;
 wire _0841_;
 wire _0842_;
 wire _0843_;
 wire _0844_;
 wire _0845_;
 wire _0846_;
 wire _0847_;
 wire _0848_;
 wire _0849_;
 wire _0850_;
 wire _0851_;
 wire _0852_;
 wire _0853_;
 wire _0854_;
 wire _0855_;
 wire _0856_;
 wire _0857_;
 wire _0858_;
 wire _0859_;
 wire _0860_;
 wire _0861_;
 wire _0862_;
 wire _0863_;
 wire _0864_;
 wire _0865_;
 wire _0866_;
 wire _0867_;
 wire _0868_;
 wire _0869_;
 wire _0870_;
 wire _0871_;
 wire _0872_;
 wire _0873_;
 wire _0874_;
 wire _0875_;
 wire _0876_;
 wire _0877_;
 wire _0878_;
 wire _0879_;
 wire _0880_;
 wire _0881_;
 wire _0882_;
 wire _0883_;
 wire _0884_;
 wire _0885_;
 wire _0886_;
 wire _0887_;
 wire _0888_;
 wire _0889_;
 wire _0890_;
 wire _0891_;
 wire _0892_;
 wire _0893_;
 wire _0894_;
 wire _0895_;
 wire _0896_;
 wire _0897_;
 wire _0898_;
 wire _0899_;
 wire _0900_;
 wire _0901_;
 wire _0902_;
 wire _0903_;
 wire _0904_;
 wire _0905_;
 wire _0906_;
 wire _0907_;
 wire _0908_;
 wire _0909_;
 wire _0910_;
 wire _0911_;
 wire _0912_;
 wire _0913_;
 wire _0914_;
 wire _0915_;
 wire _0916_;
 wire _0917_;
 wire _0918_;
 wire _0919_;
 wire _0920_;
 wire _0921_;
 wire _0922_;
 wire _0923_;
 wire _0924_;
 wire _0925_;
 wire _0926_;
 wire _0927_;
 wire _0928_;
 wire _0929_;
 wire _0930_;
 wire _0931_;
 wire _0932_;
 wire _0933_;
 wire _0934_;
 wire _0935_;
 wire _0936_;
 wire _0937_;
 wire _0938_;
 wire _0939_;
 wire _0940_;
 wire _0941_;
 wire _0942_;
 wire _0943_;
 wire _0944_;
 wire _0945_;
 wire _0946_;
 wire _0947_;
 wire _0948_;
 wire _0949_;
 wire _0950_;
 wire _0951_;
 wire _0952_;
 wire _0953_;
 wire _0954_;
 wire _0955_;
 wire _0956_;
 wire _0957_;
 wire _0958_;
 wire _0959_;
 wire _0960_;
 wire _0961_;
 wire _0962_;
 wire _0963_;
 wire _0964_;
 wire _0965_;
 wire _0966_;
 wire _0967_;
 wire _0968_;
 wire _0969_;
 wire _0970_;
 wire _0971_;
 wire _0972_;
 wire _0973_;
 wire _0974_;
 wire _0975_;
 wire _0976_;
 wire _0977_;
 wire _0978_;
 wire _0979_;
 wire _0980_;
 wire _0981_;
 wire _0982_;
 wire _0983_;
 wire _0984_;
 wire _0985_;
 wire _0986_;
 wire _0987_;
 wire _0988_;
 wire _0989_;
 wire _0990_;
 wire _0991_;
 wire _0992_;
 wire _0993_;
 wire _0994_;
 wire _0995_;
 wire _0996_;
 wire _0997_;
 wire _0998_;
 wire _0999_;
 wire _1000_;
 wire _1001_;
 wire _1002_;
 wire _1003_;
 wire _1004_;
 wire _1005_;
 wire _1006_;
 wire _1007_;
 wire _1008_;
 wire _1009_;
 wire _1010_;
 wire _1011_;
 wire _1012_;
 wire _1013_;
 wire _1014_;
 wire _1015_;
 wire _1016_;
 wire _1017_;
 wire _1018_;
 wire _1019_;
 wire _1020_;
 wire _1021_;
 wire _1022_;
 wire _1023_;
 wire _1024_;
 wire _1025_;
 wire _1026_;
 wire _1027_;
 wire _1028_;
 wire _1029_;
 wire _1030_;
 wire _1031_;
 wire _1032_;
 wire _1033_;
 wire _1034_;
 wire _1035_;
 wire _1036_;
 wire _1037_;
 wire _1038_;
 wire _1039_;
 wire _1040_;
 wire _1041_;
 wire _1042_;
 wire _1043_;
 wire _1044_;
 wire _1045_;
 wire _1046_;
 wire _1047_;
 wire _1048_;
 wire _1049_;
 wire _1050_;
 wire _1051_;
 wire _1052_;
 wire _1053_;
 wire _1054_;
 wire _1055_;
 wire _1056_;
 wire _1057_;
 wire _1058_;
 wire _1059_;
 wire _1060_;
 wire _1061_;
 wire _1062_;
 wire _1063_;
 wire _1064_;
 wire _1065_;
 wire _1066_;
 wire _1067_;
 wire _1068_;
 wire _1069_;
 wire _1070_;
 wire _1071_;
 wire _1072_;
 wire _1073_;
 wire _1074_;
 wire _1075_;
 wire _1076_;
 wire _1077_;
 wire _1078_;
 wire _1079_;
 wire _1080_;
 wire _1081_;
 wire _1082_;
 wire _1083_;
 wire _1084_;
 wire _1085_;
 wire _1086_;
 wire _1087_;
 wire _1088_;
 wire _1089_;
 wire _1090_;
 wire _1091_;
 wire _1092_;
 wire _1093_;
 wire _1094_;
 wire _1095_;
 wire _1096_;
 wire _1097_;
 wire _1098_;
 wire _1099_;
 wire _1100_;
 wire _1101_;
 wire _1102_;
 wire _1103_;
 wire _1104_;
 wire _1105_;
 wire _1106_;
 wire _1107_;
 wire _1108_;
 wire _1109_;
 wire _1110_;
 wire _1111_;
 wire _1112_;
 wire _1113_;
 wire _1114_;
 wire _1115_;
 wire _1116_;
 wire _1117_;
 wire _1118_;
 wire _1119_;
 wire _1120_;
 wire _1121_;
 wire _1122_;
 wire _1123_;
 wire _1124_;
 wire _1125_;
 wire _1126_;
 wire _1127_;
 wire _1128_;
 wire _1129_;
 wire _1130_;
 wire _1131_;
 wire _1132_;
 wire _1133_;
 wire _1134_;
 wire _1135_;
 wire _1136_;
 wire _1137_;
 wire _1138_;
 wire _1139_;
 wire _1140_;
 wire _1141_;
 wire _1142_;
 wire _1143_;
 wire _1144_;
 wire _1145_;
 wire _1146_;
 wire _1147_;
 wire _1148_;
 wire _1149_;
 wire _1150_;
 wire _1151_;
 wire _1152_;
 wire _1153_;
 wire _1154_;
 wire _1155_;
 wire _1156_;
 wire _1157_;
 wire _1158_;
 wire _1159_;
 wire _1160_;
 wire _1161_;
 wire _1162_;
 wire _1163_;
 wire _1164_;
 wire _1165_;
 wire _1166_;
 wire _1167_;
 wire _1168_;
 wire _1169_;
 wire _1170_;
 wire _1171_;
 wire _1172_;
 wire _1173_;
 wire _1174_;
 wire _1175_;
 wire _1176_;
 wire _1177_;
 wire _1178_;
 wire _1179_;
 wire _1180_;
 wire _1181_;
 wire _1182_;
 wire _1183_;
 wire _1184_;
 wire _1185_;
 wire _1186_;
 wire _1187_;
 wire _1188_;
 wire _1189_;
 wire _1190_;
 wire _1191_;
 wire _1192_;
 wire _1193_;
 wire _1194_;
 wire _1195_;
 wire _1196_;
 wire _1197_;
 wire _1198_;
 wire _1199_;
 wire _1200_;
 wire _1201_;
 wire _1202_;
 wire _1203_;
 wire _1204_;
 wire _1205_;
 wire _1206_;
 wire _1207_;
 wire _1208_;
 wire _1209_;
 wire _1210_;
 wire _1211_;
 wire _1212_;
 wire _1213_;
 wire _1214_;
 wire _1215_;
 wire _1216_;
 wire _1217_;
 wire _1218_;
 wire _1219_;
 wire _1220_;
 wire _1221_;
 wire _1222_;
 wire _1223_;
 wire _1224_;
 wire _1225_;
 wire _1226_;
 wire _1227_;
 wire _1228_;
 wire _1229_;
 wire _1230_;
 wire _1231_;
 wire _1232_;
 wire _1233_;
 wire _1234_;
 wire _1235_;
 wire _1236_;
 wire _1237_;
 wire _1238_;
 wire _1239_;
 wire _1240_;
 wire _1241_;
 wire _1242_;
 wire _1243_;
 wire _1244_;
 wire _1245_;
 wire _1246_;
 wire _1247_;
 wire _1248_;
 wire _1249_;
 wire _1250_;
 wire _1251_;
 wire _1252_;
 wire _1253_;
 wire _1254_;
 wire _1255_;
 wire _1256_;
 wire _1257_;
 wire _1258_;
 wire _1259_;
 wire _1260_;
 wire _1261_;
 wire _1262_;
 wire _1263_;
 wire _1264_;
 wire _1265_;
 wire _1266_;
 wire _1267_;
 wire _1268_;
 wire _1269_;
 wire _1270_;
 wire _1271_;
 wire _1272_;
 wire _1273_;
 wire _1274_;
 wire _1275_;
 wire _1276_;
 wire _1277_;
 wire _1278_;
 wire _1279_;
 wire _1280_;
 wire _1281_;
 wire _1282_;
 wire _1283_;
 wire _1284_;
 wire _1285_;
 wire _1286_;
 wire _1287_;
 wire _1288_;
 wire _1289_;
 wire _1290_;
 wire _1291_;
 wire _1292_;
 wire _1293_;
 wire _1294_;
 wire _1295_;
 wire _1296_;
 wire _1297_;
 wire _1298_;
 wire _1299_;
 wire _1300_;
 wire _1301_;
 wire _1302_;
 wire _1303_;
 wire _1304_;
 wire _1305_;
 wire _1306_;
 wire _1307_;
 wire _1308_;
 wire _1309_;
 wire _1310_;
 wire _1311_;
 wire _1312_;
 wire _1313_;
 wire _1314_;
 wire _1315_;
 wire _1316_;
 wire _1317_;
 wire _1318_;
 wire _1319_;
 wire _1320_;
 wire _1321_;
 wire _1322_;
 wire _1323_;
 wire _1324_;
 wire _1325_;
 wire _1326_;
 wire _1327_;
 wire _1328_;
 wire _1329_;
 wire _1330_;
 wire _1331_;
 wire _1332_;
 wire _1333_;
 wire _1334_;
 wire _1335_;
 wire _1336_;
 wire _1337_;
 wire _1338_;
 wire _1339_;
 wire _1340_;
 wire _1341_;
 wire _1342_;
 wire _1343_;
 wire _1344_;
 wire _1345_;
 wire _1346_;
 wire _1347_;
 wire _1348_;
 wire _1349_;
 wire _1350_;
 wire _1351_;
 wire _1352_;
 wire _1353_;
 wire _1354_;
 wire _1355_;
 wire _1356_;
 wire _1357_;
 wire _1358_;
 wire _1359_;
 wire _1360_;
 wire _1361_;
 wire _1362_;
 wire _1363_;
 wire _1364_;
 wire _1365_;
 wire _1366_;
 wire _1367_;
 wire _1368_;
 wire _1369_;
 wire _1370_;
 wire _1371_;
 wire _1372_;
 wire _1373_;
 wire _1374_;
 wire _1375_;
 wire _1376_;
 wire _1377_;
 wire _1378_;
 wire _1379_;
 wire _1380_;
 wire _1381_;
 wire _1382_;
 wire _1383_;
 wire _1384_;
 wire _1385_;
 wire _1386_;
 wire _1387_;
 wire _1388_;
 wire _1389_;
 wire _1390_;
 wire _1391_;
 wire _1392_;
 wire _1393_;
 wire _1394_;
 wire _1395_;
 wire _1396_;
 wire _1397_;
 wire _1398_;
 wire _1399_;
 wire _1400_;
 wire _1401_;
 wire _1402_;
 wire _1403_;
 wire _1404_;
 wire _1405_;
 wire _1406_;
 wire _1407_;
 wire _1408_;
 wire _1409_;
 wire _1410_;
 wire _1411_;
 wire _1412_;
 wire _1413_;
 wire _1414_;
 wire _1415_;
 wire _1416_;
 wire _1417_;
 wire _1418_;
 wire _1419_;
 wire _1420_;
 wire _1421_;
 wire _1422_;
 wire _1423_;
 wire _1424_;
 wire _1425_;
 wire _1426_;
 wire _1427_;
 wire _1428_;
 wire _1429_;
 wire _1430_;
 wire _1431_;
 wire _1432_;
 wire _1433_;
 wire _1434_;
 wire _1435_;
 wire _1436_;
 wire _1437_;
 wire _1438_;
 wire _1439_;
 wire _1440_;
 wire _1441_;
 wire _1442_;
 wire _1443_;
 wire _1444_;
 wire _1445_;
 wire _1446_;
 wire _1447_;
 wire _1448_;
 wire _1449_;
 wire _1450_;
 wire _1451_;
 wire _1452_;
 wire _1453_;
 wire _1454_;
 wire _1455_;
 wire _1456_;
 wire _1457_;
 wire _1458_;
 wire _1459_;
 wire _1460_;
 wire _1461_;
 wire _1462_;
 wire _1463_;
 wire net209;
 wire net210;
 wire net211;
 wire net212;
 wire net213;
 wire net214;
 wire net215;
 wire net216;
 wire net217;
 wire net218;
 wire net219;
 wire net220;
 wire net221;
 wire net222;
 wire net223;
 wire net224;
 wire net225;
 wire net226;
 wire net227;
 wire net228;
 wire net229;
 wire net230;
 wire net231;
 wire net232;
 wire net233;
 wire net234;
 wire net235;
 wire net236;
 wire net237;
 wire net238;
 wire net239;
 wire net240;
 wire net241;
 wire net242;
 wire net243;
 wire net244;
 wire net245;
 wire net246;
 wire net247;
 wire net248;
 wire net249;
 wire net250;
 wire net251;
 wire net252;
 wire net253;
 wire net254;
 wire net255;
 wire net256;
 wire net257;
 wire net258;
 wire net259;
 wire net260;
 wire net261;
 wire net262;
 wire net263;
 wire net264;
 wire net265;
 wire net266;
 wire net267;
 wire net268;
 wire net269;
 wire net270;
 wire net271;
 wire net272;
 wire net273;
 wire net274;
 wire net275;
 wire net276;
 wire net277;
 wire net278;
 wire net279;
 wire net280;
 wire net281;
 wire net282;
 wire net283;
 wire net284;
 wire net285;
 wire net286;
 wire net287;
 wire net288;
 wire net289;
 wire net290;
 wire net291;
 wire net292;
 wire net293;
 wire net294;
 wire net295;
 wire net296;
 wire net297;
 wire net298;
 wire net299;
 wire net300;
 wire net301;
 wire net302;
 wire net303;
 wire net304;
 wire net305;
 wire net306;
 wire net307;
 wire net308;
 wire net309;
 wire net310;
 wire net311;
 wire net312;
 wire net313;
 wire net314;
 wire net315;
 wire net316;
 wire net317;
 wire net318;
 wire net319;
 wire net320;
 wire net321;
 wire net322;
 wire net323;
 wire net324;
 wire net325;
 wire net326;
 wire net327;
 wire net328;
 wire net329;
 wire net330;
 wire net331;
 wire net332;
 wire net333;
 wire net334;
 wire net335;
 wire net336;
 wire net337;
 wire net338;
 wire net339;
 wire net340;
 wire net341;
 wire net342;
 wire net343;
 wire net344;
 wire net345;
 wire net346;
 wire net347;
 wire net348;
 wire net349;
 wire net350;
 wire net351;
 wire net352;
 wire net353;
 wire net354;
 wire net355;
 wire net356;
 wire net357;
 wire net358;
 wire net359;
 wire net360;
 wire net361;
 wire net362;
 wire net363;
 wire net364;
 wire net365;
 wire net366;
 wire net367;
 wire net368;
 wire net369;
 wire net370;
 wire net371;
 wire net372;
 wire net373;
 wire net374;
 wire net375;
 wire net376;
 wire net377;
 wire net378;
 wire net379;
 wire net380;
 wire net381;
 wire net382;
 wire net383;
 wire net384;
 wire net385;
 wire net386;
 wire net387;
 wire net388;
 wire net389;
 wire net390;
 wire net391;
 wire net392;
 wire net393;
 wire net394;
 wire net395;
 wire net396;
 wire net397;
 wire net398;
 wire net399;
 wire net400;
 wire net401;
 wire net402;
 wire net403;
 wire net404;
 wire net405;
 wire net406;
 wire net407;
 wire net408;
 wire net409;
 wire net410;
 wire net411;
 wire net412;
 wire net413;
 wire \addr[0] ;
 wire \addr[1] ;
 wire \addr[2] ;
 wire \addr[3] ;
 wire net7;
 wire busy_d;
 wire \chan_sel[0] ;
 wire \chan_sel[1] ;
 wire net8;
 wire net9;
 wire net10;
 wire net11;
 wire net12;
 wire net13;
 wire \ctrl[0] ;
 wire \ctrl[1] ;
 wire \ctrl[2] ;
 wire \ctrl[3] ;
 wire \ctrl[4] ;
 wire \ctrl[5] ;
 wire \ctrl[6] ;
 wire \ctrl[7] ;
 wire net14;
 wire div16;
 wire net15;
 wire net16;
 wire net17;
 wire net18;
 wire net19;
 wire net20;
 wire net21;
 wire net22;
 wire net23;
 wire net24;
 wire net25;
 wire net26;
 wire net27;
 wire net28;
 wire net29;
 wire net30;
 wire net31;
 wire net32;
 wire net33;
 wire net34;
 wire net35;
 wire net36;
 wire net37;
 wire net38;
 wire net39;
 wire net40;
 wire net41;
 wire net42;
 wire net43;
 wire net44;
 wire net45;
 wire net46;
 wire net47;
 wire net48;
 wire net49;
 wire net50;
 wire net51;
 wire net52;
 wire net53;
 wire net54;
 wire net55;
 wire net56;
 wire net57;
 wire net58;
 wire hold;
 wire net59;
 wire lock_ok;
 wire \lut_code[0] ;
 wire \lut_code[1] ;
 wire \lut_code[2] ;
 wire \lut_code[3] ;
 wire \mds_out[0] ;
 wire \mds_out[1] ;
 wire \mds_out[2] ;
 wire \mds_out[3] ;
 wire \mds_out[4] ;
 wire net60;
 wire net61;
 wire net62;
 wire net63;
 wire net64;
 wire net65;
 wire net66;
 wire net67;
 wire net68;
 wire net69;
 wire net70;
 wire net71;
 wire net72;
 wire net73;
 wire net74;
 wire net75;
 wire net76;
 wire net77;
 wire net78;
 wire net79;
 wire net80;
 wire net81;
 wire net82;
 wire net83;
 wire net84;
 wire net85;
 wire net86;
 wire net87;
 wire net88;
 wire net89;
 wire net90;
 wire net91;
 wire net92;
 wire net93;
 wire net94;
 wire \phi[0] ;
 wire \phi[10] ;
 wire \phi[11] ;
 wire \phi[1] ;
 wire \phi[2] ;
 wire \phi[3] ;
 wire \phi[4] ;
 wire \phi[5] ;
 wire \phi[6] ;
 wire \phi[7] ;
 wire \phi[8] ;
 wire \phi[9] ;
 wire pkt_busy;
 wire pkt_start;
 wire \pll_coarse[0] ;
 wire \pll_coarse[1] ;
 wire \pll_coarse[2] ;
 wire \pll_coarse[3] ;
 wire \pll_coarse[4] ;
 wire \pll_coarse[5] ;
 wire \pll_fine[0] ;
 wire \pll_fine[1] ;
 wire \pll_fine[2] ;
 wire \pll_fine[3] ;
 wire \pll_fine[4] ;
 wire \pll_fine[5] ;
 wire \pll_fine[6] ;
 wire \pll_fine[7] ;
 wire \pll_fine[8] ;
 wire pll_start;
 wire \q[0] ;
 wire \q[1] ;
 wire \r_cfg[2] ;
 wire \r_cfg[3] ;
 wire \r_cfg[4] ;
 wire \r_cfg[5] ;
 wire \r_cfg[6] ;
 wire \r_cfg[7] ;
 wire \r_manc[0] ;
 wire \r_manc[1] ;
 wire \r_manc[2] ;
 wire \r_manc[3] ;
 wire \r_manc[4] ;
 wire \r_manc[5] ;
 wire \r_ndiv[0] ;
 wire \r_ndiv[1] ;
 wire \r_ndiv[2] ;
 wire \r_ndiv[3] ;
 wire \r_ndiv[4] ;
 wire \r_ndiv[5] ;
 wire \r_ndiv[6] ;
 wire \r_ndiv[7] ;
 wire net1;
 wire seq_dco;
 wire net2;
 wire net95;
 wire net3;
 wire net4;
 wire net96;
 wire net97;
 wire net98;
 wire net99;
 wire net100;
 wire net101;
 wire net102;
 wire net103;
 wire net5;
 wire trig_hi;
 wire \trig_s[0] ;
 wire \trig_s[2] ;
 wire net104;
 wire \u_mds.acc[0] ;
 wire \u_mds.acc[1] ;
 wire \u_mds.acc[2] ;
 wire \u_mds.acc[3] ;
 wire \u_mds.acc[4] ;
 wire \u_mds.acc[5] ;
 wire \u_mds.acc[6] ;
 wire \u_mds.acc[7] ;
 wire \u_mds.gain_num[0] ;
 wire \u_mds.gain_num[1] ;
 wire \u_mds.gain_num[2] ;
 wire \u_mds.gain_num[3] ;
 wire \u_mds.gain_num[4] ;
 wire \u_mds.gain_num[5] ;
 wire \u_mds.gain_num[6] ;
 wire \u_mds.gain_num[7] ;
 wire \u_mds.gain_num[8] ;
 wire \u_pkt.aa_idx[0] ;
 wire \u_pkt.aa_idx[1] ;
 wire \u_pkt.aa_idx[2] ;
 wire \u_pkt.b_cur ;
 wire \u_pkt.b_next ;
 wire \u_pkt.b_prev ;
 wire \u_pkt.bit_idx[3] ;
 wire \u_pkt.bit_idx[4] ;
 wire \u_pkt.bit_idx[5] ;
 wire \u_pkt.bit_idx[6] ;
 wire \u_pkt.bit_idx[7] ;
 wire \u_pkt.clk_cnt[0] ;
 wire \u_pkt.clk_cnt[1] ;
 wire \u_pkt.clk_cnt[2] ;
 wire \u_pkt.clk_cnt[3] ;
 wire \u_pkt.pre_cnt[0] ;
 wire \u_pkt.pre_cnt[1] ;
 wire \u_pkt.running ;
 wire \u_pkt.wlfsr[0] ;
 wire \u_pkt.wlfsr[1] ;
 wire \u_pkt.wlfsr[2] ;
 wire \u_pkt.wlfsr[3] ;
 wire \u_pkt.wlfsr[4] ;
 wire \u_pkt.wlfsr[5] ;
 wire \u_pkt.wlfsr[6] ;
 wire \u_pll.b_now[4] ;
 wire \u_pll.b_prev[0] ;
 wire \u_pll.b_prev[1] ;
 wire \u_pll.b_prev[2] ;
 wire \u_pll.b_prev[3] ;
 wire \u_pll.b_prev[4] ;
 wire \u_pll.bcnt[0] ;
 wire \u_pll.bcnt[1] ;
 wire \u_pll.bcnt[2] ;
 wire \u_pll.bcnt[4] ;
 wire \u_pll.bcnt_n[0] ;
 wire \u_pll.bcnt_n[1] ;
 wire \u_pll.bcnt_n[2] ;
 wire \u_pll.bcnt_n[3] ;
 wire \u_pll.bcnt_n[4] ;
 wire \u_pll.cbit[0] ;
 wire \u_pll.cbit[1] ;
 wire \u_pll.cbit[2] ;
 wire \u_pll.g_s1[0] ;
 wire \u_pll.g_s1[1] ;
 wire \u_pll.g_s1[2] ;
 wire \u_pll.g_s1[3] ;
 wire \u_pll.g_s1[4] ;
 wire \u_pll.g_s2[0] ;
 wire \u_pll.g_s2[1] ;
 wire \u_pll.g_s2[2] ;
 wire \u_pll.g_s2[3] ;
 wire \u_pll.gray_f[0] ;
 wire \u_pll.gray_f[1] ;
 wire \u_pll.gray_f[2] ;
 wire \u_pll.gray_f[3] ;
 wire \u_pll.integ[0] ;
 wire \u_pll.integ[10] ;
 wire \u_pll.integ[11] ;
 wire \u_pll.integ[12] ;
 wire \u_pll.integ[1] ;
 wire \u_pll.integ[2] ;
 wire \u_pll.integ[3] ;
 wire \u_pll.integ[4] ;
 wire \u_pll.integ[5] ;
 wire \u_pll.integ[6] ;
 wire \u_pll.integ[7] ;
 wire \u_pll.integ[8] ;
 wire \u_pll.integ[9] ;
 wire \u_pll.ovf ;
 wire \u_pll.reach ;
 wire \u_pll.refdiv[0] ;
 wire \u_pll.refdiv[1] ;
 wire \u_pll.refdiv[2] ;
 wire \u_pll.st[1] ;
 wire \u_pll.st[2] ;
 wire \u_pll.ticks[0] ;
 wire \u_pll.ticks[10] ;
 wire \u_pll.ticks[1] ;
 wire \u_pll.ticks[2] ;
 wire \u_pll.ticks[3] ;
 wire \u_pll.ticks[4] ;
 wire \u_pll.ticks[5] ;
 wire \u_pll.ticks[6] ;
 wire \u_pll.ticks[7] ;
 wire \u_pll.ticks[8] ;
 wire \u_pll.ticks[9] ;
 wire \u_pll.warm ;
 wire \u_spi.cnt[0] ;
 wire \u_spi.cnt[1] ;
 wire \u_spi.cnt[2] ;
 wire \u_spi.cnt[3] ;
 wire \u_spi.csn_s[0] ;
 wire \u_spi.csn_s[1] ;
 wire \u_spi.mosi_s[0] ;
 wire \u_spi.mosi_s[1] ;
 wire \u_spi.sclk_s[0] ;
 wire \u_spi.sclk_s[1] ;
 wire \u_spi.sclk_s[2] ;
 wire \u_spi.sh[0] ;
 wire \u_spi.sh[1] ;
 wire \u_spi.sh[2] ;
 wire \u_spi.sh[3] ;
 wire \u_spi.sh[4] ;
 wire \u_spi.sh[5] ;
 wire \u_spi.sh[6] ;
 wire \u_spi.wr ;
 wire \u_spi.wr_stb ;
 wire wireless;
 wire net6;
 wire \wl_s[0] ;
 wire net105;
 wire net106;
 wire net107;
 wire net108;
 wire net109;
 wire net110;
 wire net111;
 wire net112;
 wire net113;
 wire net114;
 wire net115;
 wire net116;
 wire net117;
 wire net118;
 wire net119;
 wire net120;
 wire net121;
 wire net122;
 wire net123;
 wire net124;
 wire net125;
 wire net126;
 wire net127;
 wire net128;
 wire net129;
 wire net130;
 wire net131;
 wire net132;
 wire net133;
 wire net134;
 wire net135;
 wire net136;
 wire net137;
 wire net138;
 wire net139;
 wire net140;
 wire net141;
 wire net142;
 wire net143;
 wire net144;
 wire net145;
 wire net146;
 wire net147;
 wire net148;
 wire net149;
 wire net150;
 wire net151;
 wire net152;
 wire net153;
 wire net154;
 wire net155;
 wire net156;
 wire net157;
 wire net158;
 wire net159;
 wire net160;
 wire net161;
 wire net162;
 wire net163;
 wire net164;
 wire net165;
 wire net166;
 wire net167;
 wire net168;
 wire net169;
 wire net170;
 wire net171;
 wire net172;
 wire net173;
 wire net174;
 wire net175;
 wire net176;
 wire net177;
 wire net178;
 wire net179;
 wire net180;
 wire net181;
 wire net182;
 wire net183;
 wire net184;
 wire net185;
 wire net186;
 wire net187;
 wire net188;
 wire net189;
 wire net190;
 wire net191;
 wire net192;
 wire net193;
 wire net194;
 wire net195;
 wire net196;
 wire net197;
 wire net198;
 wire net199;
 wire net200;
 wire net201;
 wire net202;
 wire net203;
 wire net204;
 wire net205;
 wire net206;
 wire net207;
 wire net208;
 wire net;
 wire clknet_leaf_1_clk;
 wire clknet_leaf_2_clk;
 wire clknet_leaf_3_clk;
 wire clknet_leaf_4_clk;
 wire clknet_leaf_5_clk;
 wire clknet_leaf_6_clk;
 wire clknet_leaf_7_clk;
 wire clknet_leaf_8_clk;
 wire clknet_leaf_9_clk;
 wire clknet_leaf_10_clk;
 wire clknet_leaf_11_clk;
 wire clknet_leaf_12_clk;
 wire clknet_leaf_13_clk;
 wire clknet_leaf_14_clk;
 wire clknet_0_clk;
 wire clknet_2_0__leaf_clk;
 wire clknet_2_1__leaf_clk;
 wire clknet_2_2__leaf_clk;
 wire clknet_2_3__leaf_clk;
 wire clknet_0_fdiv8;
 wire clknet_1_0__leaf_fdiv8;
 wire clknet_1_1__leaf_fdiv8;
 wire net414;
 wire net415;
 wire net416;
 wire net417;
 wire net418;
 wire net419;
 wire net420;
 wire net421;
 wire net422;
 wire net423;
 wire net424;
 wire net425;
 wire net426;
 wire net427;
 wire net428;
 wire net429;
 wire net430;
 wire net431;
 wire net432;
 wire net433;
 wire net434;
 wire net435;
 wire net436;
 wire net437;
 wire net438;
 wire net439;
 wire net440;
 wire net441;
 wire net442;
 wire net443;
 wire net444;
 wire net445;
 wire net446;
 wire net447;
 wire net448;
 wire net449;
 wire net450;
 wire net451;

 sg13cmos5l_antennanp ANTENNA_1 (.A(net63));
 sg13cmos5l_fill_2 FILLER_0_0 ();
 sg13cmos5l_fill_1 FILLER_0_114 ();
 sg13cmos5l_fill_2 FILLER_0_120 ();
 sg13cmos5l_fill_1 FILLER_0_155 ();
 sg13cmos5l_fill_2 FILLER_0_183 ();
 sg13cmos5l_fill_1 FILLER_0_185 ();
 sg13cmos5l_fill_1 FILLER_0_199 ();
 sg13cmos5l_fill_1 FILLER_0_2 ();
 sg13cmos5l_fill_1 FILLER_0_261 ();
 sg13cmos5l_decap_4 FILLER_0_266 ();
 sg13cmos5l_fill_1 FILLER_0_295 ();
 sg13cmos5l_fill_1 FILLER_0_325 ();
 sg13cmos5l_fill_1 FILLER_0_342 ();
 sg13cmos5l_fill_1 FILLER_0_382 ();
 sg13cmos5l_fill_2 FILLER_0_400 ();
 sg13cmos5l_fill_1 FILLER_0_402 ();
 sg13cmos5l_fill_2 FILLER_0_411 ();
 sg13cmos5l_fill_2 FILLER_0_83 ();
 sg13cmos5l_decap_8 FILLER_10_105 ();
 sg13cmos5l_decap_8 FILLER_10_112 ();
 sg13cmos5l_fill_1 FILLER_10_119 ();
 sg13cmos5l_fill_2 FILLER_10_133 ();
 sg13cmos5l_decap_8 FILLER_10_138 ();
 sg13cmos5l_fill_2 FILLER_10_145 ();
 sg13cmos5l_fill_1 FILLER_10_147 ();
 sg13cmos5l_fill_2 FILLER_10_164 ();
 sg13cmos5l_fill_1 FILLER_10_166 ();
 sg13cmos5l_fill_2 FILLER_10_175 ();
 sg13cmos5l_fill_2 FILLER_10_181 ();
 sg13cmos5l_fill_2 FILLER_10_188 ();
 sg13cmos5l_fill_2 FILLER_10_200 ();
 sg13cmos5l_fill_1 FILLER_10_202 ();
 sg13cmos5l_decap_8 FILLER_10_207 ();
 sg13cmos5l_fill_2 FILLER_10_214 ();
 sg13cmos5l_fill_1 FILLER_10_216 ();
 sg13cmos5l_fill_1 FILLER_10_227 ();
 sg13cmos5l_fill_1 FILLER_10_232 ();
 sg13cmos5l_fill_2 FILLER_10_238 ();
 sg13cmos5l_fill_1 FILLER_10_240 ();
 sg13cmos5l_fill_2 FILLER_10_273 ();
 sg13cmos5l_fill_2 FILLER_10_286 ();
 sg13cmos5l_fill_1 FILLER_10_288 ();
 sg13cmos5l_fill_1 FILLER_10_327 ();
 sg13cmos5l_decap_8 FILLER_10_338 ();
 sg13cmos5l_fill_2 FILLER_10_357 ();
 sg13cmos5l_fill_1 FILLER_10_4 ();
 sg13cmos5l_fill_1 FILLER_10_412 ();
 sg13cmos5l_fill_2 FILLER_10_42 ();
 sg13cmos5l_decap_8 FILLER_10_63 ();
 sg13cmos5l_decap_8 FILLER_10_83 ();
 sg13cmos5l_decap_4 FILLER_10_90 ();
 sg13cmos5l_fill_1 FILLER_10_94 ();
 sg13cmos5l_decap_4 FILLER_11_109 ();
 sg13cmos5l_decap_8 FILLER_11_134 ();
 sg13cmos5l_fill_2 FILLER_11_141 ();
 sg13cmos5l_fill_1 FILLER_11_143 ();
 sg13cmos5l_fill_1 FILLER_11_189 ();
 sg13cmos5l_decap_4 FILLER_11_203 ();
 sg13cmos5l_fill_2 FILLER_11_207 ();
 sg13cmos5l_fill_2 FILLER_11_23 ();
 sg13cmos5l_decap_8 FILLER_11_250 ();
 sg13cmos5l_fill_1 FILLER_11_257 ();
 sg13cmos5l_decap_4 FILLER_11_292 ();
 sg13cmos5l_fill_1 FILLER_11_334 ();
 sg13cmos5l_fill_2 FILLER_11_351 ();
 sg13cmos5l_fill_2 FILLER_11_362 ();
 sg13cmos5l_fill_1 FILLER_11_364 ();
 sg13cmos5l_fill_1 FILLER_11_4 ();
 sg13cmos5l_fill_1 FILLER_11_405 ();
 sg13cmos5l_fill_2 FILLER_11_410 ();
 sg13cmos5l_fill_1 FILLER_11_412 ();
 sg13cmos5l_decap_4 FILLER_11_65 ();
 sg13cmos5l_fill_2 FILLER_11_76 ();
 sg13cmos5l_fill_2 FILLER_11_83 ();
 sg13cmos5l_fill_2 FILLER_11_94 ();
 sg13cmos5l_fill_1 FILLER_11_96 ();
 sg13cmos5l_fill_1 FILLER_12_106 ();
 sg13cmos5l_fill_2 FILLER_12_164 ();
 sg13cmos5l_fill_1 FILLER_12_166 ();
 sg13cmos5l_fill_1 FILLER_12_178 ();
 sg13cmos5l_decap_4 FILLER_12_213 ();
 sg13cmos5l_fill_1 FILLER_12_233 ();
 sg13cmos5l_fill_1 FILLER_12_269 ();
 sg13cmos5l_fill_2 FILLER_12_290 ();
 sg13cmos5l_decap_8 FILLER_12_331 ();
 sg13cmos5l_decap_4 FILLER_12_342 ();
 sg13cmos5l_fill_2 FILLER_12_356 ();
 sg13cmos5l_fill_2 FILLER_12_370 ();
 sg13cmos5l_fill_1 FILLER_12_372 ();
 sg13cmos5l_fill_2 FILLER_12_377 ();
 sg13cmos5l_decap_4 FILLER_12_40 ();
 sg13cmos5l_fill_2 FILLER_12_44 ();
 sg13cmos5l_fill_1 FILLER_12_51 ();
 sg13cmos5l_decap_4 FILLER_12_57 ();
 sg13cmos5l_fill_2 FILLER_12_61 ();
 sg13cmos5l_fill_1 FILLER_12_8 ();
 sg13cmos5l_decap_4 FILLER_12_92 ();
 sg13cmos5l_fill_2 FILLER_12_96 ();
 sg13cmos5l_decap_4 FILLER_13_100 ();
 sg13cmos5l_decap_4 FILLER_13_109 ();
 sg13cmos5l_fill_2 FILLER_13_135 ();
 sg13cmos5l_fill_1 FILLER_13_137 ();
 sg13cmos5l_fill_1 FILLER_13_155 ();
 sg13cmos5l_fill_1 FILLER_13_160 ();
 sg13cmos5l_fill_1 FILLER_13_207 ();
 sg13cmos5l_decap_4 FILLER_13_234 ();
 sg13cmos5l_fill_2 FILLER_13_252 ();
 sg13cmos5l_fill_2 FILLER_13_258 ();
 sg13cmos5l_fill_1 FILLER_13_273 ();
 sg13cmos5l_fill_1 FILLER_13_306 ();
 sg13cmos5l_fill_2 FILLER_13_32 ();
 sg13cmos5l_fill_2 FILLER_13_342 ();
 sg13cmos5l_fill_1 FILLER_13_344 ();
 sg13cmos5l_fill_2 FILLER_13_356 ();
 sg13cmos5l_fill_2 FILLER_13_375 ();
 sg13cmos5l_fill_1 FILLER_13_377 ();
 sg13cmos5l_fill_1 FILLER_13_392 ();
 sg13cmos5l_fill_2 FILLER_13_411 ();
 sg13cmos5l_fill_2 FILLER_13_42 ();
 sg13cmos5l_fill_1 FILLER_13_44 ();
 sg13cmos5l_decap_4 FILLER_13_87 ();
 sg13cmos5l_fill_2 FILLER_14_11 ();
 sg13cmos5l_fill_1 FILLER_14_13 ();
 sg13cmos5l_fill_1 FILLER_14_142 ();
 sg13cmos5l_fill_2 FILLER_14_148 ();
 sg13cmos5l_fill_1 FILLER_14_150 ();
 sg13cmos5l_decap_4 FILLER_14_178 ();
 sg13cmos5l_fill_1 FILLER_14_189 ();
 sg13cmos5l_fill_2 FILLER_14_196 ();
 sg13cmos5l_fill_1 FILLER_14_206 ();
 sg13cmos5l_decap_4 FILLER_14_217 ();
 sg13cmos5l_fill_1 FILLER_14_24 ();
 sg13cmos5l_decap_4 FILLER_14_242 ();
 sg13cmos5l_fill_1 FILLER_14_246 ();
 sg13cmos5l_decap_4 FILLER_14_36 ();
 sg13cmos5l_fill_2 FILLER_14_361 ();
 sg13cmos5l_fill_1 FILLER_14_371 ();
 sg13cmos5l_fill_1 FILLER_14_380 ();
 sg13cmos5l_fill_1 FILLER_14_389 ();
 sg13cmos5l_fill_2 FILLER_14_395 ();
 sg13cmos5l_fill_1 FILLER_14_397 ();
 sg13cmos5l_fill_2 FILLER_14_40 ();
 sg13cmos5l_fill_2 FILLER_14_410 ();
 sg13cmos5l_fill_1 FILLER_14_412 ();
 sg13cmos5l_fill_2 FILLER_15_0 ();
 sg13cmos5l_fill_1 FILLER_15_157 ();
 sg13cmos5l_fill_2 FILLER_15_165 ();
 sg13cmos5l_fill_1 FILLER_15_167 ();
 sg13cmos5l_decap_4 FILLER_15_177 ();
 sg13cmos5l_fill_2 FILLER_15_181 ();
 sg13cmos5l_fill_2 FILLER_15_188 ();
 sg13cmos5l_decap_8 FILLER_15_195 ();
 sg13cmos5l_decap_8 FILLER_15_202 ();
 sg13cmos5l_decap_8 FILLER_15_209 ();
 sg13cmos5l_fill_1 FILLER_15_307 ();
 sg13cmos5l_decap_4 FILLER_15_339 ();
 sg13cmos5l_fill_2 FILLER_15_343 ();
 sg13cmos5l_fill_1 FILLER_15_353 ();
 sg13cmos5l_fill_1 FILLER_15_359 ();
 sg13cmos5l_fill_2 FILLER_15_378 ();
 sg13cmos5l_fill_1 FILLER_15_380 ();
 sg13cmos5l_decap_4 FILLER_15_41 ();
 sg13cmos5l_fill_2 FILLER_15_45 ();
 sg13cmos5l_decap_8 FILLER_15_59 ();
 sg13cmos5l_decap_4 FILLER_15_66 ();
 sg13cmos5l_fill_2 FILLER_15_70 ();
 sg13cmos5l_fill_2 FILLER_15_84 ();
 sg13cmos5l_decap_8 FILLER_15_89 ();
 sg13cmos5l_fill_1 FILLER_15_96 ();
 sg13cmos5l_fill_1 FILLER_16_124 ();
 sg13cmos5l_fill_1 FILLER_16_130 ();
 sg13cmos5l_fill_1 FILLER_16_17 ();
 sg13cmos5l_fill_2 FILLER_16_220 ();
 sg13cmos5l_fill_1 FILLER_16_222 ();
 sg13cmos5l_fill_2 FILLER_16_229 ();
 sg13cmos5l_fill_1 FILLER_16_231 ();
 sg13cmos5l_decap_4 FILLER_16_237 ();
 sg13cmos5l_fill_2 FILLER_16_27 ();
 sg13cmos5l_fill_1 FILLER_16_352 ();
 sg13cmos5l_fill_1 FILLER_16_373 ();
 sg13cmos5l_fill_1 FILLER_16_4 ();
 sg13cmos5l_decap_8 FILLER_16_404 ();
 sg13cmos5l_fill_2 FILLER_16_411 ();
 sg13cmos5l_decap_8 FILLER_16_57 ();
 sg13cmos5l_decap_8 FILLER_16_64 ();
 sg13cmos5l_fill_2 FILLER_16_71 ();
 sg13cmos5l_fill_1 FILLER_16_73 ();
 sg13cmos5l_fill_1 FILLER_16_82 ();
 sg13cmos5l_fill_2 FILLER_16_88 ();
 sg13cmos5l_fill_2 FILLER_16_95 ();
 sg13cmos5l_decap_4 FILLER_17_166 ();
 sg13cmos5l_decap_8 FILLER_17_180 ();
 sg13cmos5l_fill_1 FILLER_17_197 ();
 sg13cmos5l_decap_8 FILLER_17_202 ();
 sg13cmos5l_fill_2 FILLER_17_209 ();
 sg13cmos5l_fill_1 FILLER_17_223 ();
 sg13cmos5l_fill_2 FILLER_17_23 ();
 sg13cmos5l_fill_2 FILLER_17_232 ();
 sg13cmos5l_fill_1 FILLER_17_234 ();
 sg13cmos5l_fill_1 FILLER_17_252 ();
 sg13cmos5l_fill_2 FILLER_17_262 ();
 sg13cmos5l_fill_2 FILLER_17_299 ();
 sg13cmos5l_fill_1 FILLER_17_377 ();
 sg13cmos5l_fill_2 FILLER_17_56 ();
 sg13cmos5l_fill_1 FILLER_18_163 ();
 sg13cmos5l_fill_1 FILLER_18_232 ();
 sg13cmos5l_fill_1 FILLER_18_239 ();
 sg13cmos5l_fill_2 FILLER_18_322 ();
 sg13cmos5l_fill_1 FILLER_18_338 ();
 sg13cmos5l_fill_2 FILLER_18_348 ();
 sg13cmos5l_fill_2 FILLER_18_358 ();
 sg13cmos5l_fill_2 FILLER_18_380 ();
 sg13cmos5l_fill_1 FILLER_18_382 ();
 sg13cmos5l_decap_8 FILLER_18_403 ();
 sg13cmos5l_fill_2 FILLER_18_410 ();
 sg13cmos5l_fill_1 FILLER_18_412 ();
 sg13cmos5l_fill_2 FILLER_18_42 ();
 sg13cmos5l_fill_1 FILLER_18_57 ();
 sg13cmos5l_fill_2 FILLER_18_82 ();
 sg13cmos5l_fill_1 FILLER_18_84 ();
 sg13cmos5l_fill_2 FILLER_19_12 ();
 sg13cmos5l_fill_1 FILLER_19_14 ();
 sg13cmos5l_fill_2 FILLER_19_19 ();
 sg13cmos5l_fill_2 FILLER_19_197 ();
 sg13cmos5l_fill_2 FILLER_19_205 ();
 sg13cmos5l_fill_1 FILLER_19_226 ();
 sg13cmos5l_fill_2 FILLER_19_245 ();
 sg13cmos5l_fill_1 FILLER_19_259 ();
 sg13cmos5l_fill_2 FILLER_19_265 ();
 sg13cmos5l_fill_2 FILLER_19_30 ();
 sg13cmos5l_fill_1 FILLER_19_301 ();
 sg13cmos5l_fill_1 FILLER_19_345 ();
 sg13cmos5l_fill_1 FILLER_19_358 ();
 sg13cmos5l_decap_8 FILLER_19_364 ();
 sg13cmos5l_fill_1 FILLER_19_371 ();
 sg13cmos5l_decap_4 FILLER_19_381 ();
 sg13cmos5l_fill_1 FILLER_19_385 ();
 sg13cmos5l_decap_8 FILLER_19_69 ();
 sg13cmos5l_decap_8 FILLER_19_76 ();
 sg13cmos5l_fill_1 FILLER_19_83 ();
 sg13cmos5l_fill_1 FILLER_1_0 ();
 sg13cmos5l_fill_1 FILLER_1_156 ();
 sg13cmos5l_fill_2 FILLER_1_162 ();
 sg13cmos5l_fill_1 FILLER_1_177 ();
 sg13cmos5l_fill_2 FILLER_1_192 ();
 sg13cmos5l_fill_1 FILLER_1_194 ();
 sg13cmos5l_fill_2 FILLER_1_265 ();
 sg13cmos5l_fill_1 FILLER_1_292 ();
 sg13cmos5l_fill_2 FILLER_1_302 ();
 sg13cmos5l_fill_1 FILLER_1_32 ();
 sg13cmos5l_fill_1 FILLER_1_361 ();
 sg13cmos5l_decap_8 FILLER_20_103 ();
 sg13cmos5l_fill_2 FILLER_20_110 ();
 sg13cmos5l_fill_1 FILLER_20_112 ();
 sg13cmos5l_fill_2 FILLER_20_124 ();
 sg13cmos5l_fill_2 FILLER_20_139 ();
 sg13cmos5l_fill_1 FILLER_20_149 ();
 sg13cmos5l_fill_2 FILLER_20_15 ();
 sg13cmos5l_fill_1 FILLER_20_162 ();
 sg13cmos5l_fill_1 FILLER_20_168 ();
 sg13cmos5l_decap_8 FILLER_20_173 ();
 sg13cmos5l_fill_2 FILLER_20_196 ();
 sg13cmos5l_decap_8 FILLER_20_203 ();
 sg13cmos5l_fill_1 FILLER_20_210 ();
 sg13cmos5l_fill_2 FILLER_20_242 ();
 sg13cmos5l_fill_1 FILLER_20_265 ();
 sg13cmos5l_decap_4 FILLER_20_283 ();
 sg13cmos5l_fill_2 FILLER_20_314 ();
 sg13cmos5l_fill_1 FILLER_20_316 ();
 sg13cmos5l_fill_1 FILLER_20_342 ();
 sg13cmos5l_fill_2 FILLER_20_351 ();
 sg13cmos5l_fill_2 FILLER_20_368 ();
 sg13cmos5l_fill_1 FILLER_20_395 ();
 sg13cmos5l_fill_1 FILLER_20_50 ();
 sg13cmos5l_decap_4 FILLER_20_79 ();
 sg13cmos5l_fill_2 FILLER_20_83 ();
 sg13cmos5l_decap_4 FILLER_20_95 ();
 sg13cmos5l_decap_4 FILLER_21_106 ();
 sg13cmos5l_fill_2 FILLER_21_128 ();
 sg13cmos5l_fill_2 FILLER_21_172 ();
 sg13cmos5l_fill_1 FILLER_21_178 ();
 sg13cmos5l_fill_2 FILLER_21_18 ();
 sg13cmos5l_fill_1 FILLER_21_247 ();
 sg13cmos5l_fill_1 FILLER_21_25 ();
 sg13cmos5l_fill_1 FILLER_21_327 ();
 sg13cmos5l_fill_2 FILLER_21_338 ();
 sg13cmos5l_fill_1 FILLER_21_340 ();
 sg13cmos5l_fill_1 FILLER_21_350 ();
 sg13cmos5l_fill_2 FILLER_21_366 ();
 sg13cmos5l_fill_1 FILLER_21_368 ();
 sg13cmos5l_decap_4 FILLER_21_372 ();
 sg13cmos5l_fill_2 FILLER_21_376 ();
 sg13cmos5l_fill_1 FILLER_21_4 ();
 sg13cmos5l_decap_4 FILLER_21_408 ();
 sg13cmos5l_fill_1 FILLER_21_412 ();
 sg13cmos5l_fill_1 FILLER_21_60 ();
 sg13cmos5l_fill_1 FILLER_21_74 ();
 sg13cmos5l_fill_1 FILLER_22_0 ();
 sg13cmos5l_decap_4 FILLER_22_105 ();
 sg13cmos5l_decap_4 FILLER_22_114 ();
 sg13cmos5l_fill_1 FILLER_22_123 ();
 sg13cmos5l_fill_2 FILLER_22_155 ();
 sg13cmos5l_fill_1 FILLER_22_206 ();
 sg13cmos5l_decap_4 FILLER_22_211 ();
 sg13cmos5l_fill_1 FILLER_22_215 ();
 sg13cmos5l_fill_1 FILLER_22_220 ();
 sg13cmos5l_decap_4 FILLER_22_240 ();
 sg13cmos5l_fill_2 FILLER_22_247 ();
 sg13cmos5l_fill_1 FILLER_22_249 ();
 sg13cmos5l_fill_1 FILLER_22_28 ();
 sg13cmos5l_decap_8 FILLER_22_295 ();
 sg13cmos5l_decap_8 FILLER_22_302 ();
 sg13cmos5l_fill_2 FILLER_22_309 ();
 sg13cmos5l_fill_1 FILLER_22_311 ();
 sg13cmos5l_fill_2 FILLER_22_321 ();
 sg13cmos5l_fill_1 FILLER_22_323 ();
 sg13cmos5l_decap_4 FILLER_22_349 ();
 sg13cmos5l_fill_2 FILLER_22_376 ();
 sg13cmos5l_fill_1 FILLER_22_398 ();
 sg13cmos5l_decap_8 FILLER_22_402 ();
 sg13cmos5l_decap_4 FILLER_22_409 ();
 sg13cmos5l_fill_1 FILLER_22_46 ();
 sg13cmos5l_fill_2 FILLER_22_76 ();
 sg13cmos5l_fill_1 FILLER_22_78 ();
 sg13cmos5l_fill_2 FILLER_23_104 ();
 sg13cmos5l_fill_2 FILLER_23_14 ();
 sg13cmos5l_fill_1 FILLER_23_148 ();
 sg13cmos5l_fill_1 FILLER_23_200 ();
 sg13cmos5l_fill_2 FILLER_23_237 ();
 sg13cmos5l_fill_1 FILLER_23_239 ();
 sg13cmos5l_fill_2 FILLER_23_255 ();
 sg13cmos5l_fill_1 FILLER_23_257 ();
 sg13cmos5l_decap_8 FILLER_23_271 ();
 sg13cmos5l_fill_1 FILLER_23_283 ();
 sg13cmos5l_fill_1 FILLER_23_31 ();
 sg13cmos5l_decap_8 FILLER_23_338 ();
 sg13cmos5l_fill_1 FILLER_23_345 ();
 sg13cmos5l_fill_2 FILLER_23_361 ();
 sg13cmos5l_fill_2 FILLER_23_37 ();
 sg13cmos5l_fill_2 FILLER_23_371 ();
 sg13cmos5l_fill_1 FILLER_23_373 ();
 sg13cmos5l_fill_2 FILLER_23_47 ();
 sg13cmos5l_fill_2 FILLER_23_61 ();
 sg13cmos5l_fill_1 FILLER_23_68 ();
 sg13cmos5l_fill_1 FILLER_23_8 ();
 sg13cmos5l_fill_1 FILLER_23_85 ();
 sg13cmos5l_decap_8 FILLER_23_97 ();
 sg13cmos5l_fill_1 FILLER_24_0 ();
 sg13cmos5l_fill_2 FILLER_24_106 ();
 sg13cmos5l_fill_1 FILLER_24_108 ();
 sg13cmos5l_fill_1 FILLER_24_123 ();
 sg13cmos5l_fill_2 FILLER_24_178 ();
 sg13cmos5l_fill_1 FILLER_24_180 ();
 sg13cmos5l_decap_8 FILLER_24_197 ();
 sg13cmos5l_fill_2 FILLER_24_204 ();
 sg13cmos5l_fill_1 FILLER_24_211 ();
 sg13cmos5l_fill_2 FILLER_24_217 ();
 sg13cmos5l_fill_1 FILLER_24_237 ();
 sg13cmos5l_decap_4 FILLER_24_270 ();
 sg13cmos5l_fill_2 FILLER_24_329 ();
 sg13cmos5l_fill_1 FILLER_24_331 ();
 sg13cmos5l_fill_2 FILLER_24_369 ();
 sg13cmos5l_fill_1 FILLER_24_376 ();
 sg13cmos5l_fill_2 FILLER_24_41 ();
 sg13cmos5l_fill_2 FILLER_24_63 ();
 sg13cmos5l_fill_2 FILLER_24_78 ();
 sg13cmos5l_fill_1 FILLER_24_80 ();
 sg13cmos5l_fill_2 FILLER_25_102 ();
 sg13cmos5l_decap_8 FILLER_25_117 ();
 sg13cmos5l_fill_2 FILLER_25_124 ();
 sg13cmos5l_decap_8 FILLER_25_134 ();
 sg13cmos5l_fill_2 FILLER_25_155 ();
 sg13cmos5l_fill_1 FILLER_25_157 ();
 sg13cmos5l_decap_4 FILLER_25_167 ();
 sg13cmos5l_fill_1 FILLER_25_171 ();
 sg13cmos5l_fill_2 FILLER_25_184 ();
 sg13cmos5l_fill_1 FILLER_25_186 ();
 sg13cmos5l_decap_4 FILLER_25_202 ();
 sg13cmos5l_fill_2 FILLER_25_235 ();
 sg13cmos5l_fill_2 FILLER_25_246 ();
 sg13cmos5l_fill_1 FILLER_25_252 ();
 sg13cmos5l_fill_1 FILLER_25_258 ();
 sg13cmos5l_fill_2 FILLER_25_286 ();
 sg13cmos5l_fill_1 FILLER_25_288 ();
 sg13cmos5l_decap_4 FILLER_25_293 ();
 sg13cmos5l_fill_1 FILLER_25_30 ();
 sg13cmos5l_decap_4 FILLER_25_305 ();
 sg13cmos5l_fill_1 FILLER_25_364 ();
 sg13cmos5l_decap_8 FILLER_25_369 ();
 sg13cmos5l_decap_8 FILLER_25_376 ();
 sg13cmos5l_decap_4 FILLER_25_383 ();
 sg13cmos5l_fill_1 FILLER_25_387 ();
 sg13cmos5l_fill_2 FILLER_25_396 ();
 sg13cmos5l_fill_2 FILLER_25_4 ();
 sg13cmos5l_decap_8 FILLER_25_402 ();
 sg13cmos5l_decap_4 FILLER_25_409 ();
 sg13cmos5l_decap_8 FILLER_26_145 ();
 sg13cmos5l_decap_8 FILLER_26_206 ();
 sg13cmos5l_fill_2 FILLER_26_213 ();
 sg13cmos5l_fill_1 FILLER_26_215 ();
 sg13cmos5l_fill_2 FILLER_26_222 ();
 sg13cmos5l_fill_1 FILLER_26_224 ();
 sg13cmos5l_fill_1 FILLER_26_268 ();
 sg13cmos5l_decap_4 FILLER_26_278 ();
 sg13cmos5l_fill_1 FILLER_26_282 ();
 sg13cmos5l_fill_2 FILLER_26_328 ();
 sg13cmos5l_fill_1 FILLER_26_330 ();
 sg13cmos5l_fill_2 FILLER_26_348 ();
 sg13cmos5l_fill_2 FILLER_26_411 ();
 sg13cmos5l_fill_2 FILLER_26_8 ();
 sg13cmos5l_fill_1 FILLER_27_119 ();
 sg13cmos5l_fill_2 FILLER_27_178 ();
 sg13cmos5l_fill_2 FILLER_27_188 ();
 sg13cmos5l_fill_2 FILLER_27_195 ();
 sg13cmos5l_fill_1 FILLER_27_202 ();
 sg13cmos5l_fill_2 FILLER_27_208 ();
 sg13cmos5l_fill_2 FILLER_27_228 ();
 sg13cmos5l_fill_2 FILLER_27_239 ();
 sg13cmos5l_fill_1 FILLER_27_246 ();
 sg13cmos5l_fill_2 FILLER_27_297 ();
 sg13cmos5l_fill_1 FILLER_27_299 ();
 sg13cmos5l_fill_2 FILLER_27_306 ();
 sg13cmos5l_fill_1 FILLER_27_308 ();
 sg13cmos5l_decap_4 FILLER_27_324 ();
 sg13cmos5l_decap_4 FILLER_27_351 ();
 sg13cmos5l_fill_1 FILLER_27_359 ();
 sg13cmos5l_fill_2 FILLER_27_387 ();
 sg13cmos5l_fill_1 FILLER_27_412 ();
 sg13cmos5l_fill_1 FILLER_27_66 ();
 sg13cmos5l_fill_2 FILLER_27_71 ();
 sg13cmos5l_fill_1 FILLER_28_0 ();
 sg13cmos5l_fill_2 FILLER_28_109 ();
 sg13cmos5l_fill_2 FILLER_28_116 ();
 sg13cmos5l_fill_2 FILLER_28_130 ();
 sg13cmos5l_fill_2 FILLER_28_141 ();
 sg13cmos5l_decap_8 FILLER_28_147 ();
 sg13cmos5l_fill_1 FILLER_28_154 ();
 sg13cmos5l_fill_2 FILLER_28_202 ();
 sg13cmos5l_fill_2 FILLER_28_230 ();
 sg13cmos5l_fill_1 FILLER_28_232 ();
 sg13cmos5l_fill_2 FILLER_28_243 ();
 sg13cmos5l_fill_1 FILLER_28_25 ();
 sg13cmos5l_fill_1 FILLER_28_276 ();
 sg13cmos5l_decap_4 FILLER_28_318 ();
 sg13cmos5l_fill_2 FILLER_28_326 ();
 sg13cmos5l_fill_1 FILLER_28_328 ();
 sg13cmos5l_fill_2 FILLER_28_342 ();
 sg13cmos5l_fill_2 FILLER_28_388 ();
 sg13cmos5l_fill_2 FILLER_28_410 ();
 sg13cmos5l_fill_1 FILLER_28_412 ();
 sg13cmos5l_fill_2 FILLER_28_72 ();
 sg13cmos5l_fill_2 FILLER_29_0 ();
 sg13cmos5l_fill_1 FILLER_29_113 ();
 sg13cmos5l_fill_1 FILLER_29_122 ();
 sg13cmos5l_fill_2 FILLER_29_261 ();
 sg13cmos5l_fill_2 FILLER_29_267 ();
 sg13cmos5l_fill_2 FILLER_29_272 ();
 sg13cmos5l_fill_1 FILLER_29_274 ();
 sg13cmos5l_decap_4 FILLER_29_285 ();
 sg13cmos5l_fill_1 FILLER_29_298 ();
 sg13cmos5l_decap_4 FILLER_29_303 ();
 sg13cmos5l_fill_2 FILLER_29_411 ();
 sg13cmos5l_fill_2 FILLER_2_124 ();
 sg13cmos5l_fill_1 FILLER_2_152 ();
 sg13cmos5l_fill_2 FILLER_2_176 ();
 sg13cmos5l_fill_2 FILLER_2_183 ();
 sg13cmos5l_fill_1 FILLER_2_185 ();
 sg13cmos5l_fill_1 FILLER_2_191 ();
 sg13cmos5l_decap_4 FILLER_2_204 ();
 sg13cmos5l_fill_2 FILLER_2_208 ();
 sg13cmos5l_fill_2 FILLER_2_215 ();
 sg13cmos5l_fill_1 FILLER_2_217 ();
 sg13cmos5l_decap_8 FILLER_2_234 ();
 sg13cmos5l_decap_4 FILLER_2_241 ();
 sg13cmos5l_fill_1 FILLER_2_245 ();
 sg13cmos5l_fill_2 FILLER_2_256 ();
 sg13cmos5l_decap_8 FILLER_2_262 ();
 sg13cmos5l_decap_8 FILLER_2_269 ();
 sg13cmos5l_decap_8 FILLER_2_276 ();
 sg13cmos5l_decap_8 FILLER_2_283 ();
 sg13cmos5l_decap_4 FILLER_2_290 ();
 sg13cmos5l_decap_4 FILLER_2_300 ();
 sg13cmos5l_fill_2 FILLER_2_32 ();
 sg13cmos5l_fill_2 FILLER_2_322 ();
 sg13cmos5l_fill_1 FILLER_2_356 ();
 sg13cmos5l_fill_2 FILLER_2_382 ();
 sg13cmos5l_fill_1 FILLER_2_397 ();
 sg13cmos5l_fill_2 FILLER_2_411 ();
 sg13cmos5l_fill_1 FILLER_2_59 ();
 sg13cmos5l_fill_1 FILLER_2_88 ();
 sg13cmos5l_fill_2 FILLER_30_0 ();
 sg13cmos5l_fill_1 FILLER_30_146 ();
 sg13cmos5l_fill_1 FILLER_30_200 ();
 sg13cmos5l_fill_1 FILLER_30_228 ();
 sg13cmos5l_fill_2 FILLER_30_233 ();
 sg13cmos5l_fill_1 FILLER_30_249 ();
 sg13cmos5l_decap_4 FILLER_30_254 ();
 sg13cmos5l_decap_4 FILLER_30_285 ();
 sg13cmos5l_fill_2 FILLER_30_329 ();
 sg13cmos5l_fill_1 FILLER_30_331 ();
 sg13cmos5l_fill_1 FILLER_30_341 ();
 sg13cmos5l_fill_2 FILLER_30_350 ();
 sg13cmos5l_fill_2 FILLER_30_360 ();
 sg13cmos5l_fill_1 FILLER_30_362 ();
 sg13cmos5l_fill_1 FILLER_30_372 ();
 sg13cmos5l_fill_1 FILLER_30_39 ();
 sg13cmos5l_fill_1 FILLER_30_89 ();
 sg13cmos5l_fill_1 FILLER_31_129 ();
 sg13cmos5l_fill_1 FILLER_31_160 ();
 sg13cmos5l_fill_2 FILLER_31_202 ();
 sg13cmos5l_fill_1 FILLER_31_204 ();
 sg13cmos5l_fill_2 FILLER_31_21 ();
 sg13cmos5l_fill_1 FILLER_31_234 ();
 sg13cmos5l_decap_8 FILLER_31_262 ();
 sg13cmos5l_decap_4 FILLER_31_269 ();
 sg13cmos5l_fill_1 FILLER_31_273 ();
 sg13cmos5l_fill_2 FILLER_31_277 ();
 sg13cmos5l_decap_8 FILLER_31_404 ();
 sg13cmos5l_fill_2 FILLER_31_411 ();
 sg13cmos5l_fill_2 FILLER_31_60 ();
 sg13cmos5l_fill_1 FILLER_31_75 ();
 sg13cmos5l_fill_2 FILLER_31_92 ();
 sg13cmos5l_fill_1 FILLER_32_0 ();
 sg13cmos5l_fill_1 FILLER_32_117 ();
 sg13cmos5l_fill_2 FILLER_32_122 ();
 sg13cmos5l_fill_2 FILLER_32_168 ();
 sg13cmos5l_fill_2 FILLER_32_177 ();
 sg13cmos5l_fill_1 FILLER_32_179 ();
 sg13cmos5l_fill_2 FILLER_32_211 ();
 sg13cmos5l_fill_1 FILLER_32_218 ();
 sg13cmos5l_fill_2 FILLER_32_224 ();
 sg13cmos5l_fill_1 FILLER_32_226 ();
 sg13cmos5l_decap_4 FILLER_32_236 ();
 sg13cmos5l_fill_2 FILLER_32_244 ();
 sg13cmos5l_fill_1 FILLER_32_246 ();
 sg13cmos5l_fill_2 FILLER_32_291 ();
 sg13cmos5l_fill_1 FILLER_32_327 ();
 sg13cmos5l_fill_2 FILLER_32_365 ();
 sg13cmos5l_decap_8 FILLER_32_401 ();
 sg13cmos5l_fill_1 FILLER_32_412 ();
 sg13cmos5l_fill_1 FILLER_33_155 ();
 sg13cmos5l_fill_1 FILLER_33_169 ();
 sg13cmos5l_fill_2 FILLER_33_178 ();
 sg13cmos5l_decap_8 FILLER_33_184 ();
 sg13cmos5l_fill_2 FILLER_33_200 ();
 sg13cmos5l_fill_1 FILLER_33_202 ();
 sg13cmos5l_fill_2 FILLER_33_213 ();
 sg13cmos5l_fill_1 FILLER_33_215 ();
 sg13cmos5l_fill_2 FILLER_33_334 ();
 sg13cmos5l_fill_1 FILLER_33_336 ();
 sg13cmos5l_fill_1 FILLER_33_342 ();
 sg13cmos5l_decap_4 FILLER_33_347 ();
 sg13cmos5l_fill_2 FILLER_33_351 ();
 sg13cmos5l_fill_2 FILLER_33_384 ();
 sg13cmos5l_fill_1 FILLER_34_128 ();
 sg13cmos5l_fill_2 FILLER_34_149 ();
 sg13cmos5l_decap_8 FILLER_34_202 ();
 sg13cmos5l_fill_1 FILLER_34_228 ();
 sg13cmos5l_decap_4 FILLER_34_233 ();
 sg13cmos5l_fill_1 FILLER_34_237 ();
 sg13cmos5l_fill_2 FILLER_34_325 ();
 sg13cmos5l_fill_1 FILLER_34_327 ();
 sg13cmos5l_decap_8 FILLER_34_340 ();
 sg13cmos5l_fill_2 FILLER_34_347 ();
 sg13cmos5l_fill_1 FILLER_34_374 ();
 sg13cmos5l_fill_1 FILLER_34_385 ();
 sg13cmos5l_fill_1 FILLER_34_70 ();
 sg13cmos5l_fill_1 FILLER_34_82 ();
 sg13cmos5l_fill_1 FILLER_35_136 ();
 sg13cmos5l_fill_1 FILLER_35_206 ();
 sg13cmos5l_fill_2 FILLER_35_217 ();
 sg13cmos5l_fill_2 FILLER_35_259 ();
 sg13cmos5l_fill_2 FILLER_35_307 ();
 sg13cmos5l_decap_8 FILLER_35_359 ();
 sg13cmos5l_fill_2 FILLER_35_366 ();
 sg13cmos5l_fill_1 FILLER_35_368 ();
 sg13cmos5l_fill_1 FILLER_35_400 ();
 sg13cmos5l_fill_2 FILLER_35_410 ();
 sg13cmos5l_fill_1 FILLER_35_412 ();
 sg13cmos5l_fill_2 FILLER_35_51 ();
 sg13cmos5l_fill_1 FILLER_35_61 ();
 sg13cmos5l_fill_2 FILLER_36_106 ();
 sg13cmos5l_fill_1 FILLER_36_144 ();
 sg13cmos5l_fill_1 FILLER_36_154 ();
 sg13cmos5l_fill_2 FILLER_36_186 ();
 sg13cmos5l_fill_1 FILLER_36_205 ();
 sg13cmos5l_fill_2 FILLER_36_274 ();
 sg13cmos5l_fill_1 FILLER_36_285 ();
 sg13cmos5l_fill_1 FILLER_36_291 ();
 sg13cmos5l_fill_1 FILLER_36_342 ();
 sg13cmos5l_decap_4 FILLER_36_352 ();
 sg13cmos5l_fill_1 FILLER_36_356 ();
 sg13cmos5l_fill_2 FILLER_36_379 ();
 sg13cmos5l_fill_1 FILLER_36_386 ();
 sg13cmos5l_fill_1 FILLER_36_89 ();
 sg13cmos5l_fill_1 FILLER_37_118 ();
 sg13cmos5l_fill_1 FILLER_37_140 ();
 sg13cmos5l_fill_2 FILLER_37_153 ();
 sg13cmos5l_fill_2 FILLER_37_196 ();
 sg13cmos5l_fill_1 FILLER_37_213 ();
 sg13cmos5l_fill_2 FILLER_37_226 ();
 sg13cmos5l_fill_1 FILLER_37_263 ();
 sg13cmos5l_fill_1 FILLER_37_299 ();
 sg13cmos5l_fill_1 FILLER_37_327 ();
 sg13cmos5l_fill_2 FILLER_37_382 ();
 sg13cmos5l_fill_1 FILLER_37_384 ();
 sg13cmos5l_fill_1 FILLER_37_56 ();
 sg13cmos5l_fill_2 FILLER_38_0 ();
 sg13cmos5l_fill_1 FILLER_38_130 ();
 sg13cmos5l_fill_1 FILLER_38_254 ();
 sg13cmos5l_fill_2 FILLER_38_274 ();
 sg13cmos5l_fill_1 FILLER_38_29 ();
 sg13cmos5l_fill_2 FILLER_38_338 ();
 sg13cmos5l_fill_2 FILLER_38_355 ();
 sg13cmos5l_fill_1 FILLER_38_367 ();
 sg13cmos5l_fill_2 FILLER_38_395 ();
 sg13cmos5l_fill_2 FILLER_38_411 ();
 sg13cmos5l_fill_1 FILLER_39_128 ();
 sg13cmos5l_fill_2 FILLER_39_143 ();
 sg13cmos5l_fill_2 FILLER_39_243 ();
 sg13cmos5l_fill_2 FILLER_39_264 ();
 sg13cmos5l_fill_2 FILLER_39_279 ();
 sg13cmos5l_fill_1 FILLER_39_290 ();
 sg13cmos5l_fill_2 FILLER_39_331 ();
 sg13cmos5l_fill_2 FILLER_39_341 ();
 sg13cmos5l_fill_1 FILLER_39_372 ();
 sg13cmos5l_fill_2 FILLER_39_378 ();
 sg13cmos5l_fill_2 FILLER_39_410 ();
 sg13cmos5l_fill_1 FILLER_39_412 ();
 sg13cmos5l_fill_2 FILLER_3_0 ();
 sg13cmos5l_decap_4 FILLER_3_146 ();
 sg13cmos5l_fill_2 FILLER_3_155 ();
 sg13cmos5l_fill_1 FILLER_3_157 ();
 sg13cmos5l_fill_2 FILLER_3_165 ();
 sg13cmos5l_fill_1 FILLER_3_172 ();
 sg13cmos5l_fill_2 FILLER_3_183 ();
 sg13cmos5l_decap_8 FILLER_3_208 ();
 sg13cmos5l_fill_2 FILLER_3_223 ();
 sg13cmos5l_decap_8 FILLER_3_238 ();
 sg13cmos5l_fill_2 FILLER_3_245 ();
 sg13cmos5l_fill_2 FILLER_3_25 ();
 sg13cmos5l_fill_1 FILLER_3_255 ();
 sg13cmos5l_decap_8 FILLER_3_268 ();
 sg13cmos5l_fill_1 FILLER_3_275 ();
 sg13cmos5l_decap_4 FILLER_3_285 ();
 sg13cmos5l_fill_1 FILLER_3_289 ();
 sg13cmos5l_decap_8 FILLER_3_299 ();
 sg13cmos5l_fill_2 FILLER_3_315 ();
 sg13cmos5l_fill_1 FILLER_3_350 ();
 sg13cmos5l_fill_1 FILLER_3_36 ();
 sg13cmos5l_fill_1 FILLER_3_390 ();
 sg13cmos5l_fill_1 FILLER_3_402 ();
 sg13cmos5l_fill_2 FILLER_3_411 ();
 sg13cmos5l_fill_1 FILLER_3_49 ();
 sg13cmos5l_decap_8 FILLER_3_63 ();
 sg13cmos5l_fill_2 FILLER_3_88 ();
 sg13cmos5l_fill_1 FILLER_40_171 ();
 sg13cmos5l_fill_1 FILLER_40_204 ();
 sg13cmos5l_fill_2 FILLER_40_289 ();
 sg13cmos5l_fill_1 FILLER_40_328 ();
 sg13cmos5l_fill_2 FILLER_40_358 ();
 sg13cmos5l_fill_1 FILLER_40_360 ();
 sg13cmos5l_fill_1 FILLER_40_385 ();
 sg13cmos5l_fill_2 FILLER_40_410 ();
 sg13cmos5l_fill_1 FILLER_40_412 ();
 sg13cmos5l_fill_2 FILLER_40_52 ();
 sg13cmos5l_fill_2 FILLER_40_89 ();
 sg13cmos5l_fill_2 FILLER_41_138 ();
 sg13cmos5l_fill_1 FILLER_41_145 ();
 sg13cmos5l_fill_2 FILLER_41_177 ();
 sg13cmos5l_fill_2 FILLER_41_187 ();
 sg13cmos5l_fill_2 FILLER_41_229 ();
 sg13cmos5l_fill_2 FILLER_41_302 ();
 sg13cmos5l_fill_1 FILLER_41_331 ();
 sg13cmos5l_fill_1 FILLER_41_341 ();
 sg13cmos5l_fill_2 FILLER_41_35 ();
 sg13cmos5l_fill_2 FILLER_41_374 ();
 sg13cmos5l_fill_1 FILLER_41_381 ();
 sg13cmos5l_fill_2 FILLER_41_85 ();
 sg13cmos5l_fill_1 FILLER_42_150 ();
 sg13cmos5l_fill_2 FILLER_42_223 ();
 sg13cmos5l_fill_2 FILLER_42_262 ();
 sg13cmos5l_fill_1 FILLER_42_264 ();
 sg13cmos5l_fill_2 FILLER_42_305 ();
 sg13cmos5l_fill_2 FILLER_42_365 ();
 sg13cmos5l_fill_2 FILLER_42_41 ();
 sg13cmos5l_fill_1 FILLER_42_412 ();
 sg13cmos5l_fill_2 FILLER_42_51 ();
 sg13cmos5l_fill_1 FILLER_42_93 ();
 sg13cmos5l_fill_1 FILLER_43_153 ();
 sg13cmos5l_fill_1 FILLER_43_241 ();
 sg13cmos5l_fill_2 FILLER_43_247 ();
 sg13cmos5l_fill_2 FILLER_43_262 ();
 sg13cmos5l_fill_1 FILLER_43_296 ();
 sg13cmos5l_fill_1 FILLER_43_324 ();
 sg13cmos5l_fill_1 FILLER_43_342 ();
 sg13cmos5l_fill_2 FILLER_43_376 ();
 sg13cmos5l_fill_2 FILLER_43_411 ();
 sg13cmos5l_fill_2 FILLER_43_70 ();
 sg13cmos5l_fill_2 FILLER_4_185 ();
 sg13cmos5l_decap_8 FILLER_4_241 ();
 sg13cmos5l_fill_2 FILLER_4_248 ();
 sg13cmos5l_fill_2 FILLER_4_254 ();
 sg13cmos5l_fill_1 FILLER_4_256 ();
 sg13cmos5l_fill_2 FILLER_4_262 ();
 sg13cmos5l_fill_1 FILLER_4_264 ();
 sg13cmos5l_decap_4 FILLER_4_269 ();
 sg13cmos5l_fill_2 FILLER_4_273 ();
 sg13cmos5l_decap_8 FILLER_4_280 ();
 sg13cmos5l_decap_8 FILLER_4_287 ();
 sg13cmos5l_fill_2 FILLER_4_294 ();
 sg13cmos5l_fill_1 FILLER_4_359 ();
 sg13cmos5l_fill_1 FILLER_4_385 ();
 sg13cmos5l_fill_1 FILLER_4_40 ();
 sg13cmos5l_fill_1 FILLER_4_57 ();
 sg13cmos5l_fill_2 FILLER_4_61 ();
 sg13cmos5l_fill_1 FILLER_4_81 ();
 sg13cmos5l_decap_4 FILLER_4_87 ();
 sg13cmos5l_fill_2 FILLER_4_91 ();
 sg13cmos5l_fill_2 FILLER_4_98 ();
 sg13cmos5l_decap_8 FILLER_5_105 ();
 sg13cmos5l_decap_4 FILLER_5_112 ();
 sg13cmos5l_fill_1 FILLER_5_125 ();
 sg13cmos5l_fill_2 FILLER_5_13 ();
 sg13cmos5l_decap_4 FILLER_5_130 ();
 sg13cmos5l_fill_2 FILLER_5_134 ();
 sg13cmos5l_decap_8 FILLER_5_140 ();
 sg13cmos5l_fill_2 FILLER_5_147 ();
 sg13cmos5l_decap_4 FILLER_5_159 ();
 sg13cmos5l_fill_2 FILLER_5_163 ();
 sg13cmos5l_fill_2 FILLER_5_173 ();
 sg13cmos5l_decap_8 FILLER_5_179 ();
 sg13cmos5l_decap_8 FILLER_5_186 ();
 sg13cmos5l_fill_1 FILLER_5_193 ();
 sg13cmos5l_fill_2 FILLER_5_207 ();
 sg13cmos5l_fill_1 FILLER_5_225 ();
 sg13cmos5l_fill_2 FILLER_5_251 ();
 sg13cmos5l_fill_1 FILLER_5_253 ();
 sg13cmos5l_fill_1 FILLER_5_258 ();
 sg13cmos5l_fill_2 FILLER_5_273 ();
 sg13cmos5l_fill_2 FILLER_5_302 ();
 sg13cmos5l_fill_2 FILLER_5_317 ();
 sg13cmos5l_fill_1 FILLER_5_319 ();
 sg13cmos5l_fill_2 FILLER_5_364 ();
 sg13cmos5l_fill_1 FILLER_5_366 ();
 sg13cmos5l_fill_1 FILLER_5_371 ();
 sg13cmos5l_decap_4 FILLER_5_39 ();
 sg13cmos5l_fill_1 FILLER_5_4 ();
 sg13cmos5l_decap_8 FILLER_5_55 ();
 sg13cmos5l_decap_4 FILLER_5_62 ();
 sg13cmos5l_fill_1 FILLER_5_66 ();
 sg13cmos5l_fill_2 FILLER_5_91 ();
 sg13cmos5l_fill_2 FILLER_6_110 ();
 sg13cmos5l_fill_2 FILLER_6_264 ();
 sg13cmos5l_fill_1 FILLER_6_266 ();
 sg13cmos5l_decap_4 FILLER_6_282 ();
 sg13cmos5l_fill_1 FILLER_6_286 ();
 sg13cmos5l_decap_4 FILLER_6_297 ();
 sg13cmos5l_fill_1 FILLER_6_301 ();
 sg13cmos5l_decap_8 FILLER_6_313 ();
 sg13cmos5l_fill_2 FILLER_6_32 ();
 sg13cmos5l_decap_4 FILLER_6_320 ();
 sg13cmos5l_fill_1 FILLER_6_324 ();
 sg13cmos5l_fill_1 FILLER_6_337 ();
 sg13cmos5l_fill_1 FILLER_6_34 ();
 sg13cmos5l_fill_1 FILLER_6_355 ();
 sg13cmos5l_fill_2 FILLER_6_364 ();
 sg13cmos5l_fill_2 FILLER_6_411 ();
 sg13cmos5l_decap_4 FILLER_6_62 ();
 sg13cmos5l_fill_1 FILLER_6_66 ();
 sg13cmos5l_fill_1 FILLER_6_84 ();
 sg13cmos5l_decap_8 FILLER_6_94 ();
 sg13cmos5l_fill_1 FILLER_7_128 ();
 sg13cmos5l_fill_1 FILLER_7_15 ();
 sg13cmos5l_decap_8 FILLER_7_194 ();
 sg13cmos5l_fill_2 FILLER_7_201 ();
 sg13cmos5l_fill_1 FILLER_7_203 ();
 sg13cmos5l_fill_1 FILLER_7_208 ();
 sg13cmos5l_decap_8 FILLER_7_236 ();
 sg13cmos5l_decap_4 FILLER_7_243 ();
 sg13cmos5l_fill_1 FILLER_7_256 ();
 sg13cmos5l_fill_2 FILLER_7_276 ();
 sg13cmos5l_fill_1 FILLER_7_278 ();
 sg13cmos5l_decap_8 FILLER_7_28 ();
 sg13cmos5l_decap_4 FILLER_7_284 ();
 sg13cmos5l_fill_1 FILLER_7_301 ();
 sg13cmos5l_fill_1 FILLER_7_306 ();
 sg13cmos5l_decap_4 FILLER_7_320 ();
 sg13cmos5l_fill_1 FILLER_7_35 ();
 sg13cmos5l_fill_1 FILLER_7_376 ();
 sg13cmos5l_fill_1 FILLER_7_4 ();
 sg13cmos5l_decap_4 FILLER_7_40 ();
 sg13cmos5l_fill_2 FILLER_7_44 ();
 sg13cmos5l_decap_8 FILLER_7_52 ();
 sg13cmos5l_decap_8 FILLER_7_59 ();
 sg13cmos5l_fill_2 FILLER_7_66 ();
 sg13cmos5l_fill_1 FILLER_7_68 ();
 sg13cmos5l_decap_8 FILLER_7_82 ();
 sg13cmos5l_decap_4 FILLER_7_89 ();
 sg13cmos5l_fill_1 FILLER_7_9 ();
 sg13cmos5l_decap_4 FILLER_8_103 ();
 sg13cmos5l_fill_2 FILLER_8_107 ();
 sg13cmos5l_fill_2 FILLER_8_114 ();
 sg13cmos5l_fill_1 FILLER_8_116 ();
 sg13cmos5l_fill_2 FILLER_8_130 ();
 sg13cmos5l_decap_8 FILLER_8_137 ();
 sg13cmos5l_decap_4 FILLER_8_144 ();
 sg13cmos5l_decap_8 FILLER_8_156 ();
 sg13cmos5l_fill_2 FILLER_8_163 ();
 sg13cmos5l_fill_1 FILLER_8_165 ();
 sg13cmos5l_fill_1 FILLER_8_175 ();
 sg13cmos5l_fill_2 FILLER_8_212 ();
 sg13cmos5l_fill_1 FILLER_8_214 ();
 sg13cmos5l_fill_2 FILLER_8_258 ();
 sg13cmos5l_decap_8 FILLER_8_293 ();
 sg13cmos5l_fill_1 FILLER_8_300 ();
 sg13cmos5l_decap_8 FILLER_8_306 ();
 sg13cmos5l_decap_8 FILLER_8_313 ();
 sg13cmos5l_fill_1 FILLER_8_320 ();
 sg13cmos5l_decap_4 FILLER_8_342 ();
 sg13cmos5l_decap_8 FILLER_8_35 ();
 sg13cmos5l_fill_2 FILLER_8_370 ();
 sg13cmos5l_fill_1 FILLER_8_385 ();
 sg13cmos5l_fill_2 FILLER_8_42 ();
 sg13cmos5l_fill_2 FILLER_8_61 ();
 sg13cmos5l_fill_2 FILLER_8_85 ();
 sg13cmos5l_fill_1 FILLER_8_87 ();
 sg13cmos5l_fill_1 FILLER_8_98 ();
 sg13cmos5l_fill_2 FILLER_9_108 ();
 sg13cmos5l_fill_2 FILLER_9_141 ();
 sg13cmos5l_decap_4 FILLER_9_301 ();
 sg13cmos5l_fill_1 FILLER_9_305 ();
 sg13cmos5l_fill_2 FILLER_9_31 ();
 sg13cmos5l_decap_8 FILLER_9_310 ();
 sg13cmos5l_decap_4 FILLER_9_317 ();
 sg13cmos5l_fill_1 FILLER_9_33 ();
 sg13cmos5l_fill_1 FILLER_9_349 ();
 sg13cmos5l_fill_2 FILLER_9_362 ();
 sg13cmos5l_fill_2 FILLER_9_393 ();
 sg13cmos5l_fill_1 FILLER_9_395 ();
 sg13cmos5l_fill_1 FILLER_9_4 ();
 sg13cmos5l_fill_2 FILLER_9_411 ();
 sg13cmos5l_decap_8 FILLER_9_59 ();
 sg13cmos5l_decap_8 FILLER_9_66 ();
 sg13cmos5l_fill_2 FILLER_9_73 ();
 sg13cmos5l_fill_2 FILLER_9_83 ();
 sg13cmos5l_inv_1 _1669_ (.Y(_1107_),
    .A(\u_spi.sh[6] ));
 sg13cmos5l_inv_1 _1670_ (.Y(_1108_),
    .A(\u_spi.sh[5] ));
 sg13cmos5l_inv_1 _1671_ (.Y(_1109_),
    .A(\u_spi.sh[4] ));
 sg13cmos5l_inv_1 _1672_ (.Y(_1110_),
    .A(\u_spi.sh[3] ));
 sg13cmos5l_inv_1 _1673_ (.Y(_1111_),
    .A(\u_spi.sh[2] ));
 sg13cmos5l_inv_1 _1674_ (.Y(_1112_),
    .A(\u_spi.sh[1] ));
 sg13cmos5l_inv_1 _1675_ (.Y(_1113_),
    .A(\u_spi.sh[0] ));
 sg13cmos5l_inv_1 _1676_ (.Y(_1114_),
    .A(\r_manc[5] ));
 sg13cmos5l_inv_1 _1677_ (.Y(_1115_),
    .A(net95));
 sg13cmos5l_inv_1 _1678_ (.Y(_1116_),
    .A(\chan_sel[1] ));
 sg13cmos5l_inv_1 _1679_ (.Y(_1117_),
    .A(\ctrl[6] ));
 sg13cmos5l_inv_1 _1680_ (.Y(_1118_),
    .A(\ctrl[5] ));
 sg13cmos5l_inv_1 _1681_ (.Y(_1119_),
    .A(\u_spi.cnt[0] ));
 sg13cmos5l_inv_1 _1682_ (.Y(_1120_),
    .A(\addr[1] ));
 sg13cmos5l_inv_1 _1683_ (.Y(_1121_),
    .A(\addr[0] ));
 sg13cmos5l_inv_1 _1684_ (.Y(_1122_),
    .A(net189));
 sg13cmos5l_inv_1 _1685_ (.Y(_1123_),
    .A(\u_pll.integ[11] ));
 sg13cmos5l_inv_1 _1686_ (.Y(_1124_),
    .A(\u_pll.integ[10] ));
 sg13cmos5l_inv_1 _1687_ (.Y(_1125_),
    .A(\u_pll.integ[9] ));
 sg13cmos5l_inv_1 _1688_ (.Y(_1126_),
    .A(\u_pll.integ[8] ));
 sg13cmos5l_inv_1 _1689_ (.Y(_1127_),
    .A(\u_pll.integ[6] ));
 sg13cmos5l_inv_1 _1690_ (.Y(_1128_),
    .A(\u_pll.integ[3] ));
 sg13cmos5l_inv_1 _1691_ (.Y(_1129_),
    .A(\u_pll.integ[1] ));
 sg13cmos5l_inv_1 _1692_ (.Y(_1130_),
    .A(\u_pll.cbit[2] ));
 sg13cmos5l_inv_1 _1693_ (.Y(_1131_),
    .A(\pll_coarse[3] ));
 sg13cmos5l_inv_1 _1694_ (.Y(_1132_),
    .A(\u_pkt.running ));
 sg13cmos5l_inv_1 _1695_ (.Y(_1133_),
    .A(pkt_busy));
 sg13cmos5l_inv_1 _1696_ (.Y(_1134_),
    .A(net432));
 sg13cmos5l_inv_1 _1697_ (.Y(_1135_),
    .A(net437));
 sg13cmos5l_inv_1 _1698_ (.Y(_1136_),
    .A(\u_pkt.b_next ));
 sg13cmos5l_inv_1 _1699_ (.Y(_1137_),
    .A(\u_pkt.b_prev ));
 sg13cmos5l_inv_1 _1700_ (.Y(_1138_),
    .A(\u_pkt.clk_cnt[0] ));
 sg13cmos5l_inv_1 _1701_ (.Y(_1139_),
    .A(\lut_code[3] ));
 sg13cmos5l_inv_1 _1702_ (.Y(_1140_),
    .A(\u_mds.gain_num[8] ));
 sg13cmos5l_inv_1 _1703_ (.Y(\u_pll.bcnt_n[0] ),
    .A(net436));
 sg13cmos5l_inv_1 _1704_ (.Y(_0010_),
    .A(\u_pll.bcnt[1] ));
 sg13cmos5l_inv_1 _1705_ (.Y(_1141_),
    .A(\u_pll.ticks[0] ));
 sg13cmos5l_inv_1 _1706_ (.Y(_1142_),
    .A(\u_pll.ticks[3] ));
 sg13cmos5l_inv_1 _1707_ (.Y(_1143_),
    .A(\u_pll.ticks[4] ));
 sg13cmos5l_inv_1 _1708_ (.Y(_1144_),
    .A(\u_pll.ticks[5] ));
 sg13cmos5l_inv_1 _1709_ (.Y(_1145_),
    .A(\phi[9] ));
 sg13cmos5l_inv_1 _1710_ (.Y(_1146_),
    .A(\u_pll.st[2] ));
 sg13cmos5l_inv_1 _1711_ (.Y(_1147_),
    .A(net181));
 sg13cmos5l_inv_1 _1712_ (.Y(_1148_),
    .A(hold));
 sg13cmos5l_inv_1 _1713_ (.Y(_1149_),
    .A(net176));
 sg13cmos5l_nor2b_1 _1714_ (.A(\q[0] ),
    .B_N(\q[1] ),
    .Y(_1150_));
 sg13cmos5l_nor2_1 _1715_ (.A(\ctrl[5] ),
    .B(\ctrl[4] ),
    .Y(_1151_));
 sg13cmos5l_nor2b_1 _1716_ (.A(_1150_),
    .B_N(_1151_),
    .Y(_1152_));
 sg13cmos5l_nor2_1 _1717_ (.A(pkt_start),
    .B(_1152_),
    .Y(_1153_));
 sg13cmos5l_nand2_1 _1718_ (.Y(_1154_),
    .A(\mds_out[3] ),
    .B(_1153_));
 sg13cmos5l_inv_1 _1719_ (.Y(net63),
    .A(_1154_));
 sg13cmos5l_nand2_1 _1720_ (.Y(_1155_),
    .A(\mds_out[0] ),
    .B(_1153_));
 sg13cmos5l_inv_1 _1721_ (.Y(net60),
    .A(_1155_));
 sg13cmos5l_nor2b_1 _1722_ (.A(net185),
    .B_N(\pll_fine[8] ),
    .Y(_1156_));
 sg13cmos5l_a21oi_1 _1723_ (.A1(\r_ndiv[7] ),
    .A2(net185),
    .Y(net56),
    .B1(_1156_));
 sg13cmos5l_inv_1 _1724_ (.Y(net28),
    .A(net56));
 sg13cmos5l_mux2_1 _1725_ (.A0(\pll_fine[5] ),
    .A1(\r_ndiv[4] ),
    .S(net185),
    .X(net25));
 sg13cmos5l_mux2_1 _1726_ (.A0(\pll_fine[6] ),
    .A1(\r_ndiv[5] ),
    .S(net185),
    .X(net26));
 sg13cmos5l_mux2_1 _1727_ (.A0(\pll_fine[7] ),
    .A1(\r_ndiv[6] ),
    .S(net185),
    .X(net27));
 sg13cmos5l_nand2_1 _1728_ (.Y(_1157_),
    .A(\mds_out[2] ),
    .B(_1153_));
 sg13cmos5l_inv_1 _1729_ (.Y(net62),
    .A(_1157_));
 sg13cmos5l_nand2_1 _1730_ (.Y(net66),
    .A(\mds_out[4] ),
    .B(_1153_));
 sg13cmos5l_inv_1 _1731_ (.Y(net64),
    .A(net66));
 sg13cmos5l_nand2_1 _1732_ (.Y(_1158_),
    .A(\mds_out[1] ),
    .B(_1153_));
 sg13cmos5l_inv_1 _1733_ (.Y(net61),
    .A(_1158_));
 sg13cmos5l_xor2_1 _1734_ (.B(\u_pll.bcnt[1] ),
    .A(\u_pll.bcnt[0] ),
    .X(\u_pll.bcnt_n[1] ));
 sg13cmos5l_nand3_1 _1735_ (.B(\u_pll.bcnt[1] ),
    .C(\u_pll.bcnt[2] ),
    .A(\u_pll.bcnt[0] ),
    .Y(_1159_));
 sg13cmos5l_a21o_1 _1736_ (.A2(\u_pll.bcnt[1] ),
    .A1(\u_pll.bcnt[0] ),
    .B1(\u_pll.bcnt[2] ),
    .X(_1160_));
 sg13cmos5l_and2_1 _1737_ (.A(_1159_),
    .B(_1160_),
    .X(\u_pll.bcnt_n[2] ));
 sg13cmos5l_nor2_1 _1738_ (.A(\u_pll.bcnt_n[1] ),
    .B(\u_pll.bcnt_n[2] ),
    .Y(_1161_));
 sg13cmos5l_a21oi_1 _1739_ (.A1(net434),
    .A2(\u_pll.bcnt_n[1] ),
    .Y(_0011_),
    .B1(_1161_));
 sg13cmos5l_nand4_1 _1740_ (.B(\u_pll.bcnt[1] ),
    .C(\u_pll.bcnt[2] ),
    .A(\u_pll.bcnt[0] ),
    .Y(_1162_),
    .D(div16));
 sg13cmos5l_nor2b_1 _1741_ (.A(div16),
    .B_N(_1159_),
    .Y(_1163_));
 sg13cmos5l_xnor2_1 _1742_ (.Y(\u_pll.bcnt_n[3] ),
    .A(div16),
    .B(_1159_));
 sg13cmos5l_xor2_1 _1743_ (.B(_1160_),
    .A(div16),
    .X(_0012_));
 sg13cmos5l_xnor2_1 _1744_ (.Y(\u_pll.bcnt_n[4] ),
    .A(\u_pll.bcnt[4] ),
    .B(_1162_));
 sg13cmos5l_xnor2_1 _1745_ (.Y(_0013_),
    .A(net438),
    .B(_1163_));
 sg13cmos5l_nor2_1 _1746_ (.A(net28),
    .B(net27),
    .Y(net52));
 sg13cmos5l_inv_1 _1747_ (.Y(net37),
    .A(net52));
 sg13cmos5l_nor2_1 _1748_ (.A(net159),
    .B(net37),
    .Y(net50));
 sg13cmos5l_inv_1 _1749_ (.Y(net35),
    .A(net50));
 sg13cmos5l_and2_1 _1750_ (.A(net25),
    .B(net159),
    .X(_1164_));
 sg13cmos5l_nand2_1 _1751_ (.Y(_1165_),
    .A(net25),
    .B(net159));
 sg13cmos5l_nor2_1 _1752_ (.A(net37),
    .B(_1164_),
    .Y(net51));
 sg13cmos5l_inv_1 _1753_ (.Y(net36),
    .A(net51));
 sg13cmos5l_a21oi_1 _1754_ (.A1(net159),
    .A2(net27),
    .Y(net54),
    .B1(net28));
 sg13cmos5l_inv_1 _1755_ (.Y(net39),
    .A(net54));
 sg13cmos5l_nor2_1 _1756_ (.A(net25),
    .B(net159),
    .Y(_1166_));
 sg13cmos5l_or2_1 _1757_ (.X(_1167_),
    .B(net159),
    .A(net25));
 sg13cmos5l_a21oi_1 _1758_ (.A1(net27),
    .A2(_1167_),
    .Y(net53),
    .B1(net28));
 sg13cmos5l_inv_1 _1759_ (.Y(net38),
    .A(net53));
 sg13cmos5l_a21oi_1 _1760_ (.A1(net56),
    .A2(_1165_),
    .Y(net40),
    .B1(net52));
 sg13cmos5l_inv_1 _1761_ (.Y(net55),
    .A(net40));
 sg13cmos5l_nand2_1 _1762_ (.Y(net46),
    .A(net28),
    .B(net27));
 sg13cmos5l_inv_1 _1763_ (.Y(net31),
    .A(net46));
 sg13cmos5l_o21ai_1 _1764_ (.B1(net28),
    .Y(net58),
    .A1(net159),
    .A2(net27));
 sg13cmos5l_inv_1 _1765_ (.Y(net43),
    .A(net58));
 sg13cmos5l_o21ai_1 _1766_ (.B1(net28),
    .Y(net57),
    .A1(net27),
    .A2(_1167_));
 sg13cmos5l_inv_1 _1767_ (.Y(net42),
    .A(net57));
 sg13cmos5l_o21ai_1 _1768_ (.B1(net28),
    .Y(net45),
    .A1(net27),
    .A2(_1164_));
 sg13cmos5l_inv_1 _1769_ (.Y(net30),
    .A(net45));
 sg13cmos5l_nand2_1 _1770_ (.Y(net47),
    .A(_1167_),
    .B(net31));
 sg13cmos5l_inv_1 _1771_ (.Y(net32),
    .A(net47));
 sg13cmos5l_nand2_1 _1772_ (.Y(net48),
    .A(net26),
    .B(net31));
 sg13cmos5l_inv_1 _1773_ (.Y(net33),
    .A(net48));
 sg13cmos5l_nand2_1 _1774_ (.Y(net49),
    .A(_1164_),
    .B(net31));
 sg13cmos5l_inv_1 _1775_ (.Y(net34),
    .A(net49));
 sg13cmos5l_or2_1 _1776_ (.X(net14),
    .B(seq_dco),
    .A(net188));
 sg13cmos5l_nand2_1 _1777_ (.Y(_1168_),
    .A(\ctrl[0] ),
    .B(net14));
 sg13cmos5l_inv_1 _1778_ (.Y(net94),
    .A(_1168_));
 sg13cmos5l_nor2b_1 _1779_ (.A(wireless),
    .B_N(\ctrl[1] ),
    .Y(net103));
 sg13cmos5l_and2_1 _1780_ (.A(net89),
    .B(net103),
    .X(net98));
 sg13cmos5l_and2_1 _1781_ (.A(net90),
    .B(net103),
    .X(net99));
 sg13cmos5l_and2_1 _1782_ (.A(net91),
    .B(net103),
    .X(net100));
 sg13cmos5l_and2_1 _1783_ (.A(net92),
    .B(net103),
    .X(net101));
 sg13cmos5l_and2_1 _1784_ (.A(net93),
    .B(net103),
    .X(net102));
 sg13cmos5l_nor2b_1 _1785_ (.A(wireless),
    .B_N(\ctrl[2] ),
    .Y(net87));
 sg13cmos5l_and2_1 _1786_ (.A(div16),
    .B(net87),
    .X(net88));
 sg13cmos5l_nand2_1 _1787_ (.Y(net29),
    .A(net52),
    .B(_1166_));
 sg13cmos5l_inv_1 _1788_ (.Y(net44),
    .A(net29));
 sg13cmos5l_nor2_1 _1789_ (.A(pll_start),
    .B(net162),
    .Y(_1169_));
 sg13cmos5l_nand2b_1 _1790_ (.Y(_1170_),
    .B(net170),
    .A_N(pll_start));
 sg13cmos5l_and3_1 _1791_ (.X(_1171_),
    .A(\u_pll.refdiv[0] ),
    .B(\u_pll.refdiv[1] ),
    .C(\u_pll.refdiv[2] ));
 sg13cmos5l_nand2_1 _1792_ (.Y(_1172_),
    .A(net182),
    .B(net153));
 sg13cmos5l_nor3_1 _1793_ (.A(_1141_),
    .B(\u_pll.ticks[4] ),
    .C(\u_pll.ticks[5] ),
    .Y(_1173_));
 sg13cmos5l_nand3_1 _1794_ (.B(_1143_),
    .C(_1144_),
    .A(\u_pll.ticks[0] ),
    .Y(_1174_));
 sg13cmos5l_nand4_1 _1795_ (.B(\u_pll.ticks[2] ),
    .C(\u_pll.ticks[7] ),
    .A(\u_pll.ticks[1] ),
    .Y(_1175_),
    .D(\u_pll.ticks[6] ));
 sg13cmos5l_nand2_1 _1796_ (.Y(_1176_),
    .A(\u_pll.ticks[9] ),
    .B(\u_pll.ticks[8] ));
 sg13cmos5l_nand4_1 _1797_ (.B(\u_pll.ticks[10] ),
    .C(\u_pll.ticks[9] ),
    .A(\u_pll.ticks[3] ),
    .Y(_1177_),
    .D(\u_pll.ticks[8] ));
 sg13cmos5l_or3_1 _1798_ (.A(_1174_),
    .B(_1175_),
    .C(_1177_),
    .X(_1178_));
 sg13cmos5l_inv_1 _1799_ (.Y(_1179_),
    .A(_1178_));
 sg13cmos5l_or2_1 _1800_ (.X(_1180_),
    .B(_1178_),
    .A(_1172_));
 sg13cmos5l_nor3_1 _1801_ (.A(_1174_),
    .B(_1175_),
    .C(_1177_),
    .Y(_1181_));
 sg13cmos5l_a21oi_1 _1802_ (.A1(_1148_),
    .A2(_1180_),
    .Y(_0009_),
    .B1(net157));
 sg13cmos5l_nor2_1 _1803_ (.A(\u_pll.ticks[1] ),
    .B(\u_pll.ticks[2] ),
    .Y(_1182_));
 sg13cmos5l_nor4_1 _1804_ (.A(\u_pll.ticks[6] ),
    .B(\u_pll.ticks[10] ),
    .C(\u_pll.ticks[9] ),
    .D(\u_pll.ticks[8] ),
    .Y(_1183_));
 sg13cmos5l_nand2_1 _1805_ (.Y(_1184_),
    .A(_1182_),
    .B(_1183_));
 sg13cmos5l_o21ai_1 _1806_ (.B1(net167),
    .Y(_1185_),
    .A1(_1142_),
    .A2(\u_pll.ticks[7] ));
 sg13cmos5l_a21o_1 _1807_ (.A2(\u_pll.ticks[7] ),
    .A1(_1142_),
    .B1(net167),
    .X(_1186_));
 sg13cmos5l_nand4_1 _1808_ (.B(_1173_),
    .C(_1185_),
    .A(net154),
    .Y(_1187_),
    .D(_1186_));
 sg13cmos5l_nor2_1 _1809_ (.A(_1184_),
    .B(_1187_),
    .Y(_1188_));
 sg13cmos5l_nor2_1 _1810_ (.A(_1146_),
    .B(_1188_),
    .Y(_1189_));
 sg13cmos5l_nor2_1 _1811_ (.A(net191),
    .B(_1146_),
    .Y(_1190_));
 sg13cmos5l_nor3_1 _1812_ (.A(pll_start),
    .B(_1189_),
    .C(_1190_),
    .Y(_1191_));
 sg13cmos5l_nor2_1 _1813_ (.A(net164),
    .B(_1191_),
    .Y(_0008_));
 sg13cmos5l_nand2b_1 _1814_ (.Y(_1192_),
    .B(net182),
    .A_N(net154));
 sg13cmos5l_inv_1 _1815_ (.Y(_1193_),
    .A(_1192_));
 sg13cmos5l_nand2_1 _1816_ (.Y(_1194_),
    .A(net183),
    .B(_1178_));
 sg13cmos5l_nand2_1 _1817_ (.Y(_1195_),
    .A(_1192_),
    .B(_1194_));
 sg13cmos5l_nor3_1 _1818_ (.A(_1146_),
    .B(_1184_),
    .C(_1187_),
    .Y(_1196_));
 sg13cmos5l_a21oi_1 _1819_ (.A1(net191),
    .A2(_1196_),
    .Y(_1197_),
    .B1(_1195_));
 sg13cmos5l_nor2_1 _1820_ (.A(net157),
    .B(_1197_),
    .Y(_0007_));
 sg13cmos5l_nand2_1 _1821_ (.Y(_1198_),
    .A(\q[1] ),
    .B(\q[0] ));
 sg13cmos5l_nor2_1 _1822_ (.A(\q[1] ),
    .B(\q[0] ),
    .Y(_1199_));
 sg13cmos5l_nor2b_1 _1823_ (.A(_1199_),
    .B_N(_1151_),
    .Y(_1200_));
 sg13cmos5l_and2_1 _1824_ (.A(_1198_),
    .B(_1200_),
    .X(net104));
 sg13cmos5l_nor2b_1 _1825_ (.A(net104),
    .B_N(lock_ok),
    .Y(net59));
 sg13cmos5l_mux2_1 _1826_ (.A0(\pll_coarse[0] ),
    .A1(\r_manc[0] ),
    .S(net188),
    .X(net8));
 sg13cmos5l_mux2_1 _1827_ (.A0(\pll_coarse[1] ),
    .A1(\r_manc[1] ),
    .S(net188),
    .X(net9));
 sg13cmos5l_mux2_1 _1828_ (.A0(\pll_coarse[2] ),
    .A1(\r_manc[2] ),
    .S(net186),
    .X(net10));
 sg13cmos5l_nand2_1 _1829_ (.Y(_1201_),
    .A(\r_manc[3] ),
    .B(net186));
 sg13cmos5l_o21ai_1 _1830_ (.B1(_1201_),
    .Y(net11),
    .A1(net186),
    .A2(_1131_));
 sg13cmos5l_mux2_1 _1831_ (.A0(\pll_coarse[4] ),
    .A1(\r_manc[4] ),
    .S(net186),
    .X(net12));
 sg13cmos5l_nor2_1 _1832_ (.A(net186),
    .B(\pll_coarse[5] ),
    .Y(_1202_));
 sg13cmos5l_a21oi_1 _1833_ (.A1(_1114_),
    .A2(net186),
    .Y(net13),
    .B1(_1202_));
 sg13cmos5l_nand2b_1 _1834_ (.Y(net15),
    .B(\pll_fine[0] ),
    .A_N(net185));
 sg13cmos5l_inv_1 _1835_ (.Y(net20),
    .A(net15));
 sg13cmos5l_nor2_1 _1836_ (.A(net185),
    .B(\pll_fine[1] ),
    .Y(_1203_));
 sg13cmos5l_nand2b_1 _1837_ (.Y(_1204_),
    .B(net188),
    .A_N(\r_ndiv[0] ));
 sg13cmos5l_nand2b_1 _1838_ (.Y(net16),
    .B(_1204_),
    .A_N(_1203_));
 sg13cmos5l_inv_1 _1839_ (.Y(net21),
    .A(net16));
 sg13cmos5l_nor2b_1 _1840_ (.A(net186),
    .B_N(\pll_fine[2] ),
    .Y(_1205_));
 sg13cmos5l_a21o_1 _1841_ (.A2(net186),
    .A1(\r_ndiv[1] ),
    .B1(_1205_),
    .X(net22));
 sg13cmos5l_inv_1 _1842_ (.Y(net17),
    .A(net22));
 sg13cmos5l_nor2b_1 _1843_ (.A(net185),
    .B_N(\pll_fine[3] ),
    .Y(_1206_));
 sg13cmos5l_a21o_1 _1844_ (.A2(net187),
    .A1(\r_ndiv[2] ),
    .B1(_1206_),
    .X(net23));
 sg13cmos5l_inv_1 _1845_ (.Y(net18),
    .A(net23));
 sg13cmos5l_nor2b_1 _1846_ (.A(net187),
    .B_N(\pll_fine[4] ),
    .Y(_1207_));
 sg13cmos5l_a21o_1 _1847_ (.A2(net187),
    .A1(\r_ndiv[3] ),
    .B1(_1207_),
    .X(net24));
 sg13cmos5l_inv_1 _1848_ (.Y(net19),
    .A(net24));
 sg13cmos5l_nor4_1 _1849_ (.A(\addr[3] ),
    .B(\addr[2] ),
    .C(_1120_),
    .D(\addr[0] ),
    .Y(_1208_));
 sg13cmos5l_and2_1 _1850_ (.A(\u_spi.wr_stb ),
    .B(net149),
    .X(_1209_));
 sg13cmos5l_nand2_1 _1851_ (.Y(_1210_),
    .A(\u_spi.wr_stb ),
    .B(net149));
 sg13cmos5l_nand2_1 _1852_ (.Y(_1211_),
    .A(\r_cfg[7] ),
    .B(_1210_));
 sg13cmos5l_nand2_1 _1853_ (.Y(_1212_),
    .A(net95),
    .B(net140));
 sg13cmos5l_and3_1 _1854_ (.X(_1213_),
    .A(net174),
    .B(_1211_),
    .C(_1212_));
 sg13cmos5l_inv_1 _1855_ (.Y(_0191_),
    .A(net125));
 sg13cmos5l_o21ai_1 _1856_ (.B1(net174),
    .Y(_1214_),
    .A1(\r_cfg[4] ),
    .A2(net140));
 sg13cmos5l_a21o_1 _1857_ (.A2(net140),
    .A1(_1109_),
    .B1(_1214_),
    .X(_1215_));
 sg13cmos5l_inv_1 _1858_ (.Y(_0188_),
    .A(_1215_));
 sg13cmos5l_o21ai_1 _1859_ (.B1(net174),
    .Y(_1216_),
    .A1(\r_cfg[5] ),
    .A2(net140));
 sg13cmos5l_a21o_1 _1860_ (.A2(net140),
    .A1(_1108_),
    .B1(_1216_),
    .X(_1217_));
 sg13cmos5l_inv_1 _1861_ (.Y(_0189_),
    .A(net124));
 sg13cmos5l_o21ai_1 _1862_ (.B1(net174),
    .Y(_1218_),
    .A1(\r_cfg[2] ),
    .A2(net140));
 sg13cmos5l_a21oi_1 _1863_ (.A1(_1111_),
    .A2(net141),
    .Y(_0186_),
    .B1(_1218_));
 sg13cmos5l_nand2_1 _1864_ (.Y(_1219_),
    .A(_1110_),
    .B(net140));
 sg13cmos5l_o21ai_1 _1865_ (.B1(_1219_),
    .Y(_1220_),
    .A1(\r_cfg[3] ),
    .A2(net140));
 sg13cmos5l_nor2b_1 _1866_ (.A(_1220_),
    .B_N(net121),
    .Y(_1221_));
 sg13cmos5l_inv_1 _1867_ (.Y(_1222_),
    .A(_1221_));
 sg13cmos5l_and2_1 _1868_ (.A(net172),
    .B(_1220_),
    .X(_1223_));
 sg13cmos5l_inv_1 _1869_ (.Y(_0187_),
    .A(_1223_));
 sg13cmos5l_nand2b_1 _1870_ (.Y(_1224_),
    .B(_1223_),
    .A_N(net121));
 sg13cmos5l_nand3_1 _1871_ (.B(_1222_),
    .C(_1224_),
    .A(_0189_),
    .Y(_1225_));
 sg13cmos5l_nor2_1 _1872_ (.A(_1215_),
    .B(net123),
    .Y(_1226_));
 sg13cmos5l_o21ai_1 _1873_ (.B1(_1226_),
    .Y(_1227_),
    .A1(net121),
    .A2(_1223_));
 sg13cmos5l_o21ai_1 _1874_ (.B1(_1227_),
    .Y(_1228_),
    .A1(net118),
    .A2(_1225_));
 sg13cmos5l_nand2_1 _1875_ (.Y(_1229_),
    .A(net125),
    .B(_1228_));
 sg13cmos5l_nand2_1 _1876_ (.Y(_1230_),
    .A(_0187_),
    .B(_1226_));
 sg13cmos5l_nor2_1 _1877_ (.A(net123),
    .B(net121),
    .Y(_1231_));
 sg13cmos5l_a21oi_1 _1878_ (.A1(_1224_),
    .A2(_1230_),
    .Y(_1232_),
    .B1(_1231_));
 sg13cmos5l_nor3_1 _1879_ (.A(_1215_),
    .B(_0189_),
    .C(_1221_),
    .Y(_1233_));
 sg13cmos5l_nand2_1 _1880_ (.Y(_1234_),
    .A(\r_cfg[6] ),
    .B(_1210_));
 sg13cmos5l_o21ai_1 _1881_ (.B1(_1234_),
    .Y(_1235_),
    .A1(_1107_),
    .A2(_1210_));
 sg13cmos5l_nand2_1 _1882_ (.Y(_1236_),
    .A(net174),
    .B(_1235_));
 sg13cmos5l_inv_1 _1883_ (.Y(_0190_),
    .A(net117));
 sg13cmos5l_a221oi_1 _1884_ (.B2(net174),
    .C1(_1233_),
    .B1(_1235_),
    .A1(net119),
    .Y(_1237_),
    .A2(_1232_));
 sg13cmos5l_a21oi_1 _1885_ (.A1(_0188_),
    .A2(net121),
    .Y(_1238_),
    .B1(_1223_));
 sg13cmos5l_and2_1 _1886_ (.A(net124),
    .B(_1238_),
    .X(_1239_));
 sg13cmos5l_nor2_1 _1887_ (.A(net118),
    .B(_1221_),
    .Y(_1240_));
 sg13cmos5l_nand2_1 _1888_ (.Y(_1241_),
    .A(_0189_),
    .B(_1240_));
 sg13cmos5l_o21ai_1 _1889_ (.B1(net119),
    .Y(_1242_),
    .A1(_0187_),
    .A2(_1241_));
 sg13cmos5l_a21o_1 _1890_ (.A2(_1241_),
    .A1(_1238_),
    .B1(_1242_),
    .X(_1243_));
 sg13cmos5l_nand2_1 _1891_ (.Y(_1244_),
    .A(net121),
    .B(_1220_));
 sg13cmos5l_o21ai_1 _1892_ (.B1(net122),
    .Y(_1245_),
    .A1(_1215_),
    .A2(net123));
 sg13cmos5l_a21oi_1 _1893_ (.A1(_1226_),
    .A2(_1244_),
    .Y(_1246_),
    .B1(net119));
 sg13cmos5l_a21oi_1 _1894_ (.A1(_1245_),
    .A2(_1246_),
    .Y(_1247_),
    .B1(net117));
 sg13cmos5l_a22oi_1 _1895_ (.Y(_0000_),
    .B1(_1243_),
    .B2(_1247_),
    .A2(_1237_),
    .A1(_1229_));
 sg13cmos5l_and2_1 _1896_ (.A(net118),
    .B(_1224_),
    .X(_1248_));
 sg13cmos5l_a221oi_1 _1897_ (.B2(_1222_),
    .C1(net123),
    .B1(_1248_),
    .A1(_1215_),
    .Y(_1249_),
    .A2(_1244_));
 sg13cmos5l_nand2b_1 _1898_ (.Y(_1250_),
    .B(net118),
    .A_N(_1220_));
 sg13cmos5l_a21oi_1 _1899_ (.A1(net121),
    .A2(_1250_),
    .Y(_1251_),
    .B1(_0189_));
 sg13cmos5l_nand2b_1 _1900_ (.Y(_1252_),
    .B(net118),
    .A_N(net121));
 sg13cmos5l_o21ai_1 _1901_ (.B1(_1223_),
    .Y(_1253_),
    .A1(net123),
    .A2(_1252_));
 sg13cmos5l_nand3_1 _1902_ (.B(_0190_),
    .C(_1253_),
    .A(_1230_),
    .Y(_1254_));
 sg13cmos5l_o21ai_1 _1903_ (.B1(net117),
    .Y(_1255_),
    .A1(_1249_),
    .A2(_1251_));
 sg13cmos5l_nand2_1 _1904_ (.Y(_1256_),
    .A(_1254_),
    .B(_1255_));
 sg13cmos5l_o21ai_1 _1905_ (.B1(_1250_),
    .Y(_1257_),
    .A1(net118),
    .A2(_0187_));
 sg13cmos5l_nor2_1 _1906_ (.A(_0189_),
    .B(net117),
    .Y(_1258_));
 sg13cmos5l_a21oi_1 _1907_ (.A1(_1257_),
    .A2(_1258_),
    .Y(_1259_),
    .B1(net125));
 sg13cmos5l_and2_1 _1908_ (.A(_0189_),
    .B(_1235_),
    .X(_1260_));
 sg13cmos5l_nand2_1 _1909_ (.Y(_1261_),
    .A(_1222_),
    .B(_1252_));
 sg13cmos5l_nand2_1 _1910_ (.Y(_1262_),
    .A(_1215_),
    .B(net124));
 sg13cmos5l_nand2_1 _1911_ (.Y(_1263_),
    .A(net117),
    .B(_1262_));
 sg13cmos5l_a22oi_1 _1912_ (.Y(_1264_),
    .B1(_1262_),
    .B2(net117),
    .A2(_1261_),
    .A1(_1260_));
 sg13cmos5l_a22oi_1 _1913_ (.Y(_0001_),
    .B1(_1259_),
    .B2(_1264_),
    .A2(_1256_),
    .A1(net125));
 sg13cmos5l_xor2_1 _1914_ (.B(_1262_),
    .A(net122),
    .X(_1265_));
 sg13cmos5l_a21oi_1 _1915_ (.A1(net119),
    .A2(_1265_),
    .Y(_1266_),
    .B1(_0190_));
 sg13cmos5l_o21ai_1 _1916_ (.B1(net125),
    .Y(_1267_),
    .A1(_1228_),
    .A2(_1239_));
 sg13cmos5l_nand2_1 _1917_ (.Y(_1268_),
    .A(_1224_),
    .B(_1240_));
 sg13cmos5l_nand4_1 _1918_ (.B(net123),
    .C(_1252_),
    .A(net119),
    .Y(_1269_),
    .D(_1268_));
 sg13cmos5l_xnor2_1 _1919_ (.Y(_1270_),
    .A(_1215_),
    .B(net122));
 sg13cmos5l_a22oi_1 _1920_ (.Y(_1271_),
    .B1(_1227_),
    .B2(_1270_),
    .A2(net124),
    .A1(net119));
 sg13cmos5l_nor2_1 _1921_ (.A(_1236_),
    .B(_1271_),
    .Y(_1272_));
 sg13cmos5l_a22oi_1 _1922_ (.Y(_0002_),
    .B1(_1269_),
    .B2(_1272_),
    .A2(_1267_),
    .A1(_1266_));
 sg13cmos5l_nand2_1 _1923_ (.Y(_1273_),
    .A(_1224_),
    .B(_1233_));
 sg13cmos5l_or2_1 _1924_ (.X(_1274_),
    .B(_1262_),
    .A(_0187_));
 sg13cmos5l_nand3_1 _1925_ (.B(_1273_),
    .C(_1274_),
    .A(_1225_),
    .Y(_1275_));
 sg13cmos5l_nand2b_1 _1926_ (.Y(_1276_),
    .B(_1252_),
    .A_N(_1225_));
 sg13cmos5l_o21ai_1 _1927_ (.B1(_1220_),
    .Y(_1277_),
    .A1(_0188_),
    .A2(net122));
 sg13cmos5l_a21oi_1 _1928_ (.A1(net124),
    .A2(_1277_),
    .Y(_1278_),
    .B1(_1236_));
 sg13cmos5l_a221oi_1 _1929_ (.B2(_1278_),
    .C1(net125),
    .B1(_1276_),
    .A1(_1236_),
    .Y(_1279_),
    .A2(_1275_));
 sg13cmos5l_nand2_1 _1930_ (.Y(_1280_),
    .A(_1250_),
    .B(_1268_));
 sg13cmos5l_xnor2_1 _1931_ (.Y(_1281_),
    .A(net123),
    .B(_1280_));
 sg13cmos5l_a21oi_1 _1932_ (.A1(_0187_),
    .A2(_1226_),
    .Y(_1282_),
    .B1(_0190_));
 sg13cmos5l_nor2_1 _1933_ (.A(net123),
    .B(_1240_),
    .Y(_1283_));
 sg13cmos5l_or2_1 _1934_ (.X(_1284_),
    .B(_1283_),
    .A(_1233_));
 sg13cmos5l_a22oi_1 _1935_ (.Y(_1285_),
    .B1(_1282_),
    .B2(_1284_),
    .A2(_1281_),
    .A1(_0190_));
 sg13cmos5l_a21oi_1 _1936_ (.A1(net125),
    .A2(_1285_),
    .Y(_0003_),
    .B1(_1279_));
 sg13cmos5l_o21ai_1 _1937_ (.B1(_1240_),
    .Y(_1286_),
    .A1(net124),
    .A2(_1280_));
 sg13cmos5l_a21oi_1 _1938_ (.A1(_1250_),
    .A2(_1283_),
    .Y(_1287_),
    .B1(net117));
 sg13cmos5l_o21ai_1 _1939_ (.B1(_1230_),
    .Y(_1288_),
    .A1(_0189_),
    .A2(_1221_));
 sg13cmos5l_o21ai_1 _1940_ (.B1(net125),
    .Y(_1289_),
    .A1(_1263_),
    .A2(_1288_));
 sg13cmos5l_a21oi_1 _1941_ (.A1(_1286_),
    .A2(_1287_),
    .Y(_1290_),
    .B1(_1289_));
 sg13cmos5l_xnor2_1 _1942_ (.Y(_1291_),
    .A(net118),
    .B(_1224_));
 sg13cmos5l_a21oi_1 _1943_ (.A1(_0187_),
    .A2(_1231_),
    .Y(_1292_),
    .B1(_1257_));
 sg13cmos5l_o21ai_1 _1944_ (.B1(net117),
    .Y(_1293_),
    .A1(_1220_),
    .A2(_1252_));
 sg13cmos5l_o21ai_1 _1945_ (.B1(_1259_),
    .Y(_1294_),
    .A1(_1292_),
    .A2(_1293_));
 sg13cmos5l_a21oi_1 _1946_ (.A1(_1260_),
    .A2(_1291_),
    .Y(_1295_),
    .B1(_1294_));
 sg13cmos5l_nor2_1 _1947_ (.A(_1290_),
    .B(_1295_),
    .Y(_0004_));
 sg13cmos5l_o21ai_1 _1948_ (.B1(_1260_),
    .Y(_1296_),
    .A1(net118),
    .A2(_1224_));
 sg13cmos5l_nor2_1 _1949_ (.A(net119),
    .B(_1282_),
    .Y(_1297_));
 sg13cmos5l_nand2_1 _1950_ (.Y(_1298_),
    .A(net119),
    .B(_1274_));
 sg13cmos5l_nor2_1 _1951_ (.A(_1283_),
    .B(_1298_),
    .Y(_1299_));
 sg13cmos5l_o21ai_1 _1952_ (.B1(_1296_),
    .Y(_0005_),
    .A1(_1297_),
    .A2(_1299_));
 sg13cmos5l_o21ai_1 _1953_ (.B1(_0191_),
    .Y(_0018_),
    .A1(_1235_),
    .A2(_1274_));
 sg13cmos5l_inv_1 _1954_ (.Y(_0019_),
    .A(_0018_));
 sg13cmos5l_nand2_1 _1955_ (.Y(_1300_),
    .A(_0190_),
    .B(_1274_));
 sg13cmos5l_a22oi_1 _1956_ (.Y(_0006_),
    .B1(_0019_),
    .B2(_1300_),
    .A2(_1282_),
    .A1(_1213_));
 sg13cmos5l_a21oi_1 _1957_ (.A1(_1155_),
    .A2(_1158_),
    .Y(_1301_),
    .B1(_1157_));
 sg13cmos5l_nor2_1 _1958_ (.A(net63),
    .B(_1301_),
    .Y(_1302_));
 sg13cmos5l_o21ai_1 _1959_ (.B1(net66),
    .Y(_1303_),
    .A1(net63),
    .A2(_1301_));
 sg13cmos5l_inv_1 _1960_ (.Y(net71),
    .A(_1303_));
 sg13cmos5l_xnor2_1 _1961_ (.Y(_1304_),
    .A(net66),
    .B(_1302_));
 sg13cmos5l_nor3_1 _1962_ (.A(net60),
    .B(net62),
    .C(net61),
    .Y(_1305_));
 sg13cmos5l_nor2_1 _1963_ (.A(_1301_),
    .B(_1305_),
    .Y(_1306_));
 sg13cmos5l_nor2b_1 _1964_ (.A(_1306_),
    .B_N(_1304_),
    .Y(_1307_));
 sg13cmos5l_or2_1 _1965_ (.X(_1308_),
    .B(_1307_),
    .A(\mds_out[4] ));
 sg13cmos5l_inv_1 _1966_ (.Y(net67),
    .A(_1308_));
 sg13cmos5l_nor2b_1 _1967_ (.A(_1305_),
    .B_N(_1302_),
    .Y(_1309_));
 sg13cmos5l_nor2_1 _1968_ (.A(\mds_out[1] ),
    .B(_1155_),
    .Y(_1310_));
 sg13cmos5l_inv_1 _1969_ (.Y(_1311_),
    .A(_1310_));
 sg13cmos5l_o21ai_1 _1970_ (.B1(_1311_),
    .Y(_1312_),
    .A1(\mds_out[0] ),
    .A2(_1158_));
 sg13cmos5l_a21oi_1 _1971_ (.A1(_1309_),
    .A2(_1312_),
    .Y(net69),
    .B1(_1308_));
 sg13cmos5l_nand3_1 _1972_ (.B(net61),
    .C(_1302_),
    .A(\mds_out[0] ),
    .Y(_1313_));
 sg13cmos5l_and2_1 _1973_ (.A(net69),
    .B(_1313_),
    .X(net70));
 sg13cmos5l_nand2b_1 _1974_ (.Y(_1314_),
    .B(net63),
    .A_N(_1305_));
 sg13cmos5l_a21oi_1 _1975_ (.A1(_1310_),
    .A2(_1314_),
    .Y(net72),
    .B1(_1303_));
 sg13cmos5l_a21oi_1 _1976_ (.A1(_1312_),
    .A2(_1314_),
    .Y(net73),
    .B1(_1303_));
 sg13cmos5l_nor2_1 _1977_ (.A(\mds_out[4] ),
    .B(_1154_),
    .Y(net74));
 sg13cmos5l_nor2_1 _1978_ (.A(\mds_out[4] ),
    .B(_1314_),
    .Y(net75));
 sg13cmos5l_nor2_1 _1979_ (.A(\mds_out[2] ),
    .B(_1311_),
    .Y(_1315_));
 sg13cmos5l_or2_1 _1980_ (.X(_1316_),
    .B(_1315_),
    .A(_1314_));
 sg13cmos5l_nor2_1 _1981_ (.A(\mds_out[4] ),
    .B(_1316_),
    .Y(net77));
 sg13cmos5l_nor4_1 _1982_ (.A(\mds_out[0] ),
    .B(\mds_out[2] ),
    .C(_1154_),
    .D(_1158_),
    .Y(_1317_));
 sg13cmos5l_nor3_1 _1983_ (.A(\mds_out[4] ),
    .B(_1316_),
    .C(_1317_),
    .Y(net78));
 sg13cmos5l_and2_1 _1984_ (.A(net64),
    .B(_1314_),
    .X(_1318_));
 sg13cmos5l_inv_1 _1985_ (.Y(net80),
    .A(_1318_));
 sg13cmos5l_o21ai_1 _1986_ (.B1(_1318_),
    .Y(net65),
    .A1(_1302_),
    .A2(_1310_));
 sg13cmos5l_o21ai_1 _1987_ (.B1(_1318_),
    .Y(net76),
    .A1(_1302_),
    .A2(_1312_));
 sg13cmos5l_a21oi_1 _1988_ (.A1(\mds_out[3] ),
    .A2(_1301_),
    .Y(_1319_),
    .B1(net66));
 sg13cmos5l_inv_1 _1989_ (.Y(net84),
    .A(_1319_));
 sg13cmos5l_nand4_1 _1990_ (.B(\mds_out[1] ),
    .C(net60),
    .A(\mds_out[2] ),
    .Y(_1320_),
    .D(_1319_));
 sg13cmos5l_and2_1 _1991_ (.A(net76),
    .B(_1320_),
    .X(net79));
 sg13cmos5l_nand2_1 _1992_ (.Y(net81),
    .A(net64),
    .B(_1316_));
 sg13cmos5l_a22oi_1 _1993_ (.Y(net82),
    .B1(_1317_),
    .B2(_1304_),
    .A2(_1316_),
    .A1(net64));
 sg13cmos5l_a21o_1 _1994_ (.A2(\mds_out[2] ),
    .A1(\mds_out[3] ),
    .B1(net66),
    .X(net83));
 sg13cmos5l_a21oi_1 _1995_ (.A1(_1307_),
    .A2(_1310_),
    .Y(net85),
    .B1(_1319_));
 sg13cmos5l_a21oi_1 _1996_ (.A1(_1307_),
    .A2(_1312_),
    .Y(net86),
    .B1(_1319_));
 sg13cmos5l_a21oi_1 _1997_ (.A1(_1309_),
    .A2(_1310_),
    .Y(net68),
    .B1(_1308_));
 sg13cmos5l_nand3_1 _1998_ (.B(\u_mds.acc[6] ),
    .C(\u_mds.gain_num[6] ),
    .A(net206),
    .Y(_1321_));
 sg13cmos5l_nor2_1 _1999_ (.A(_1139_),
    .B(\u_mds.gain_num[2] ),
    .Y(_1322_));
 sg13cmos5l_nand3_1 _2000_ (.B(\u_mds.gain_num[3] ),
    .C(_1322_),
    .A(net200),
    .Y(_1323_));
 sg13cmos5l_nand2_1 _2001_ (.Y(_1324_),
    .A(net203),
    .B(\u_mds.gain_num[4] ));
 sg13cmos5l_a21o_1 _2002_ (.A2(\u_mds.gain_num[3] ),
    .A1(net201),
    .B1(_1322_),
    .X(_1325_));
 sg13cmos5l_and2_1 _2003_ (.A(_1323_),
    .B(_1325_),
    .X(_1326_));
 sg13cmos5l_nand2b_1 _2004_ (.Y(_1327_),
    .B(_1326_),
    .A_N(_1324_));
 sg13cmos5l_nand2_1 _2005_ (.Y(_1328_),
    .A(_1323_),
    .B(_1327_));
 sg13cmos5l_nand2_1 _2006_ (.Y(_1329_),
    .A(net203),
    .B(\u_mds.gain_num[5] ));
 sg13cmos5l_nor2_1 _2007_ (.A(_1139_),
    .B(\u_mds.gain_num[3] ),
    .Y(_1330_));
 sg13cmos5l_nand3_1 _2008_ (.B(\u_mds.gain_num[4] ),
    .C(_1330_),
    .A(net201),
    .Y(_1331_));
 sg13cmos5l_a21o_1 _2009_ (.A2(\u_mds.gain_num[4] ),
    .A1(net201),
    .B1(_1330_),
    .X(_1332_));
 sg13cmos5l_and2_1 _2010_ (.A(_1331_),
    .B(_1332_),
    .X(_1333_));
 sg13cmos5l_nand2b_1 _2011_ (.Y(_1334_),
    .B(_1333_),
    .A_N(_1329_));
 sg13cmos5l_xnor2_1 _2012_ (.Y(_1335_),
    .A(_1329_),
    .B(_1333_));
 sg13cmos5l_nand2_1 _2013_ (.Y(_1336_),
    .A(_1328_),
    .B(_1335_));
 sg13cmos5l_a21o_1 _2014_ (.A2(\u_mds.gain_num[6] ),
    .A1(net206),
    .B1(\u_mds.acc[6] ),
    .X(_1337_));
 sg13cmos5l_nand2_1 _2015_ (.Y(_1338_),
    .A(_1321_),
    .B(_1337_));
 sg13cmos5l_xnor2_1 _2016_ (.Y(_1339_),
    .A(_1328_),
    .B(_1335_));
 sg13cmos5l_o21ai_1 _2017_ (.B1(_1336_),
    .Y(_1340_),
    .A1(_1338_),
    .A2(_1339_));
 sg13cmos5l_nand3_1 _2018_ (.B(\u_mds.acc[7] ),
    .C(\u_mds.gain_num[7] ),
    .A(net206),
    .Y(_1341_));
 sg13cmos5l_a21o_1 _2019_ (.A2(\u_mds.gain_num[7] ),
    .A1(net206),
    .B1(\u_mds.acc[7] ),
    .X(_1342_));
 sg13cmos5l_nand2_1 _2020_ (.Y(_1343_),
    .A(_1341_),
    .B(_1342_));
 sg13cmos5l_nand2_1 _2021_ (.Y(_1344_),
    .A(_1331_),
    .B(_1334_));
 sg13cmos5l_nand2_1 _2022_ (.Y(_1345_),
    .A(net203),
    .B(\u_mds.gain_num[6] ));
 sg13cmos5l_nor2_1 _2023_ (.A(_1139_),
    .B(\u_mds.gain_num[4] ),
    .Y(_1346_));
 sg13cmos5l_nand3_1 _2024_ (.B(\u_mds.gain_num[5] ),
    .C(_1346_),
    .A(net200),
    .Y(_1347_));
 sg13cmos5l_a21o_1 _2025_ (.A2(\u_mds.gain_num[5] ),
    .A1(net200),
    .B1(_1346_),
    .X(_1348_));
 sg13cmos5l_and2_1 _2026_ (.A(_1347_),
    .B(_1348_),
    .X(_1349_));
 sg13cmos5l_nand2b_1 _2027_ (.Y(_1350_),
    .B(_1349_),
    .A_N(_1345_));
 sg13cmos5l_xnor2_1 _2028_ (.Y(_1351_),
    .A(_1345_),
    .B(_1349_));
 sg13cmos5l_nand2_1 _2029_ (.Y(_1352_),
    .A(_1344_),
    .B(_1351_));
 sg13cmos5l_xnor2_1 _2030_ (.Y(_1353_),
    .A(_1344_),
    .B(_1351_));
 sg13cmos5l_xor2_1 _2031_ (.B(_1353_),
    .A(_1343_),
    .X(_1354_));
 sg13cmos5l_nand2_1 _2032_ (.Y(_1355_),
    .A(_1340_),
    .B(_1354_));
 sg13cmos5l_nor2_1 _2033_ (.A(_1340_),
    .B(_1354_),
    .Y(_1356_));
 sg13cmos5l_xor2_1 _2034_ (.B(_1354_),
    .A(_1340_),
    .X(_1357_));
 sg13cmos5l_xnor2_1 _2035_ (.Y(_1358_),
    .A(_1321_),
    .B(_1357_));
 sg13cmos5l_nor2_1 _2036_ (.A(_1139_),
    .B(\u_mds.gain_num[1] ),
    .Y(_1359_));
 sg13cmos5l_nand3_1 _2037_ (.B(\u_mds.gain_num[2] ),
    .C(_1359_),
    .A(net201),
    .Y(_1360_));
 sg13cmos5l_nand2_1 _2038_ (.Y(_1361_),
    .A(net203),
    .B(\u_mds.gain_num[3] ));
 sg13cmos5l_a21o_1 _2039_ (.A2(\u_mds.gain_num[2] ),
    .A1(net201),
    .B1(_1359_),
    .X(_1362_));
 sg13cmos5l_and2_1 _2040_ (.A(_1360_),
    .B(_1362_),
    .X(_1363_));
 sg13cmos5l_nand2b_1 _2041_ (.Y(_1364_),
    .B(_1363_),
    .A_N(_1361_));
 sg13cmos5l_nand2_1 _2042_ (.Y(_1365_),
    .A(_1360_),
    .B(_1364_));
 sg13cmos5l_xnor2_1 _2043_ (.Y(_1366_),
    .A(_1324_),
    .B(_1326_));
 sg13cmos5l_nand2_1 _2044_ (.Y(_1367_),
    .A(_1365_),
    .B(_1366_));
 sg13cmos5l_nand3_1 _2045_ (.B(\u_mds.acc[5] ),
    .C(\u_mds.gain_num[5] ),
    .A(net206),
    .Y(_1368_));
 sg13cmos5l_a21o_1 _2046_ (.A2(\u_mds.gain_num[5] ),
    .A1(net206),
    .B1(\u_mds.acc[5] ),
    .X(_1369_));
 sg13cmos5l_nand2_1 _2047_ (.Y(_1370_),
    .A(_1368_),
    .B(_1369_));
 sg13cmos5l_xnor2_1 _2048_ (.Y(_1371_),
    .A(_1365_),
    .B(_1366_));
 sg13cmos5l_o21ai_1 _2049_ (.B1(_1367_),
    .Y(_1372_),
    .A1(_1370_),
    .A2(_1371_));
 sg13cmos5l_xor2_1 _2050_ (.B(_1339_),
    .A(_1338_),
    .X(_1373_));
 sg13cmos5l_nand2_1 _2051_ (.Y(_1374_),
    .A(_1372_),
    .B(_1373_));
 sg13cmos5l_nor2_1 _2052_ (.A(_1372_),
    .B(_1373_),
    .Y(_1375_));
 sg13cmos5l_xor2_1 _2053_ (.B(_1373_),
    .A(_1372_),
    .X(_1376_));
 sg13cmos5l_o21ai_1 _2054_ (.B1(_1374_),
    .Y(_1377_),
    .A1(_1368_),
    .A2(_1375_));
 sg13cmos5l_nand2_1 _2055_ (.Y(_1378_),
    .A(_1358_),
    .B(_1377_));
 sg13cmos5l_xnor2_1 _2056_ (.Y(_1379_),
    .A(_1368_),
    .B(_1376_));
 sg13cmos5l_nor2_1 _2057_ (.A(_1139_),
    .B(\u_mds.gain_num[0] ),
    .Y(_1380_));
 sg13cmos5l_nand2_1 _2058_ (.Y(_1381_),
    .A(net202),
    .B(\u_mds.gain_num[1] ));
 sg13cmos5l_nand3_1 _2059_ (.B(\u_mds.gain_num[1] ),
    .C(_1380_),
    .A(net202),
    .Y(_1382_));
 sg13cmos5l_nand2_1 _2060_ (.Y(_1383_),
    .A(net203),
    .B(\u_mds.gain_num[2] ));
 sg13cmos5l_xnor2_1 _2061_ (.Y(_1384_),
    .A(_1380_),
    .B(_1381_));
 sg13cmos5l_nand2b_1 _2062_ (.Y(_1385_),
    .B(_1384_),
    .A_N(_1383_));
 sg13cmos5l_nand2_1 _2063_ (.Y(_1386_),
    .A(_1382_),
    .B(_1385_));
 sg13cmos5l_xnor2_1 _2064_ (.Y(_1387_),
    .A(_1361_),
    .B(_1363_));
 sg13cmos5l_nand2_1 _2065_ (.Y(_1388_),
    .A(_1386_),
    .B(_1387_));
 sg13cmos5l_nand3_1 _2066_ (.B(\u_mds.acc[4] ),
    .C(\u_mds.gain_num[4] ),
    .A(net205),
    .Y(_1389_));
 sg13cmos5l_a21o_1 _2067_ (.A2(\u_mds.gain_num[4] ),
    .A1(net205),
    .B1(\u_mds.acc[4] ),
    .X(_1390_));
 sg13cmos5l_nand2_1 _2068_ (.Y(_1391_),
    .A(_1389_),
    .B(_1390_));
 sg13cmos5l_xnor2_1 _2069_ (.Y(_1392_),
    .A(_1386_),
    .B(_1387_));
 sg13cmos5l_o21ai_1 _2070_ (.B1(_1388_),
    .Y(_1393_),
    .A1(_1391_),
    .A2(_1392_));
 sg13cmos5l_xor2_1 _2071_ (.B(_1371_),
    .A(_1370_),
    .X(_1394_));
 sg13cmos5l_nand2_1 _2072_ (.Y(_1395_),
    .A(_1393_),
    .B(_1394_));
 sg13cmos5l_nor2_1 _2073_ (.A(_1393_),
    .B(_1394_),
    .Y(_1396_));
 sg13cmos5l_xor2_1 _2074_ (.B(_1394_),
    .A(_1393_),
    .X(_1397_));
 sg13cmos5l_o21ai_1 _2075_ (.B1(_1395_),
    .Y(_1398_),
    .A1(_1389_),
    .A2(_1396_));
 sg13cmos5l_nand2_1 _2076_ (.Y(_1399_),
    .A(_1379_),
    .B(_1398_));
 sg13cmos5l_xnor2_1 _2077_ (.Y(_1400_),
    .A(_1389_),
    .B(_1397_));
 sg13cmos5l_nand2_1 _2078_ (.Y(_1401_),
    .A(\lut_code[1] ),
    .B(\u_mds.gain_num[0] ));
 sg13cmos5l_nor2_1 _2079_ (.A(_1381_),
    .B(_1401_),
    .Y(_1402_));
 sg13cmos5l_xnor2_1 _2080_ (.Y(_1403_),
    .A(_1383_),
    .B(_1384_));
 sg13cmos5l_nand2_1 _2081_ (.Y(_1404_),
    .A(_1402_),
    .B(_1403_));
 sg13cmos5l_xor2_1 _2082_ (.B(_1403_),
    .A(_1402_),
    .X(_1405_));
 sg13cmos5l_inv_1 _2083_ (.Y(_1406_),
    .A(_1405_));
 sg13cmos5l_and3_1 _2084_ (.X(_1407_),
    .A(\lut_code[3] ),
    .B(net204),
    .C(\u_mds.gain_num[3] ));
 sg13cmos5l_a21oi_1 _2085_ (.A1(net204),
    .A2(\u_mds.gain_num[3] ),
    .Y(_1408_),
    .B1(\lut_code[3] ));
 sg13cmos5l_nor2_1 _2086_ (.A(_1407_),
    .B(_1408_),
    .Y(_1409_));
 sg13cmos5l_xnor2_1 _2087_ (.Y(_1410_),
    .A(\u_mds.acc[3] ),
    .B(_1409_));
 sg13cmos5l_o21ai_1 _2088_ (.B1(_1404_),
    .Y(_1411_),
    .A1(_1406_),
    .A2(_1410_));
 sg13cmos5l_xor2_1 _2089_ (.B(_1392_),
    .A(_1391_),
    .X(_1412_));
 sg13cmos5l_nand2_1 _2090_ (.Y(_1413_),
    .A(_1411_),
    .B(_1412_));
 sg13cmos5l_a21o_1 _2091_ (.A2(_1409_),
    .A1(\u_mds.acc[3] ),
    .B1(_1407_),
    .X(_1414_));
 sg13cmos5l_inv_1 _2092_ (.Y(_1415_),
    .A(_1414_));
 sg13cmos5l_xnor2_1 _2093_ (.Y(_1416_),
    .A(_1411_),
    .B(_1412_));
 sg13cmos5l_o21ai_1 _2094_ (.B1(_1413_),
    .Y(_1417_),
    .A1(_1415_),
    .A2(_1416_));
 sg13cmos5l_xor2_1 _2095_ (.B(_1410_),
    .A(_1405_),
    .X(_1418_));
 sg13cmos5l_nand3_1 _2096_ (.B(\u_mds.gain_num[2] ),
    .C(\u_mds.acc[2] ),
    .A(net204),
    .Y(_1419_));
 sg13cmos5l_a22oi_1 _2097_ (.Y(_1420_),
    .B1(\u_mds.gain_num[1] ),
    .B2(\lut_code[1] ),
    .A2(\u_mds.gain_num[0] ),
    .A1(net202));
 sg13cmos5l_or2_1 _2098_ (.X(_1421_),
    .B(_1420_),
    .A(_1402_));
 sg13cmos5l_a21o_1 _2099_ (.A2(\u_mds.gain_num[2] ),
    .A1(net204),
    .B1(\u_mds.acc[2] ),
    .X(_1422_));
 sg13cmos5l_nand2_1 _2100_ (.Y(_1423_),
    .A(_1419_),
    .B(_1422_));
 sg13cmos5l_o21ai_1 _2101_ (.B1(_1419_),
    .Y(_1424_),
    .A1(_1421_),
    .A2(_1423_));
 sg13cmos5l_nor2b_1 _2102_ (.A(_1418_),
    .B_N(_1424_),
    .Y(_1425_));
 sg13cmos5l_inv_1 _2103_ (.Y(_1426_),
    .A(_1425_));
 sg13cmos5l_xnor2_1 _2104_ (.Y(_1427_),
    .A(_1415_),
    .B(_1416_));
 sg13cmos5l_nor2_1 _2105_ (.A(_1426_),
    .B(_1427_),
    .Y(_1428_));
 sg13cmos5l_nand3_1 _2106_ (.B(\u_mds.gain_num[1] ),
    .C(\u_mds.acc[1] ),
    .A(net204),
    .Y(_1429_));
 sg13cmos5l_a21o_1 _2107_ (.A2(\u_mds.gain_num[1] ),
    .A1(net204),
    .B1(\u_mds.acc[1] ),
    .X(_1430_));
 sg13cmos5l_nand2_1 _2108_ (.Y(_1431_),
    .A(_1429_),
    .B(_1430_));
 sg13cmos5l_o21ai_1 _2109_ (.B1(_1429_),
    .Y(_1432_),
    .A1(_1401_),
    .A2(_1431_));
 sg13cmos5l_xor2_1 _2110_ (.B(_1423_),
    .A(_1421_),
    .X(_1433_));
 sg13cmos5l_nand2_1 _2111_ (.Y(_1434_),
    .A(_1432_),
    .B(_1433_));
 sg13cmos5l_xor2_1 _2112_ (.B(_1424_),
    .A(_1418_),
    .X(_1435_));
 sg13cmos5l_xor2_1 _2113_ (.B(_1431_),
    .A(_1401_),
    .X(_1436_));
 sg13cmos5l_and3_1 _2114_ (.X(_1437_),
    .A(net204),
    .B(\u_mds.gain_num[0] ),
    .C(\u_mds.acc[0] ));
 sg13cmos5l_nand2_1 _2115_ (.Y(_1438_),
    .A(_1436_),
    .B(_1437_));
 sg13cmos5l_xnor2_1 _2116_ (.Y(_1439_),
    .A(_1432_),
    .B(_1433_));
 sg13cmos5l_nor2_1 _2117_ (.A(_1438_),
    .B(_1439_),
    .Y(_1440_));
 sg13cmos5l_xor2_1 _2118_ (.B(_1435_),
    .A(_1434_),
    .X(_1441_));
 sg13cmos5l_nand2_1 _2119_ (.Y(_1442_),
    .A(_1440_),
    .B(_1441_));
 sg13cmos5l_o21ai_1 _2120_ (.B1(_1442_),
    .Y(_1443_),
    .A1(_1434_),
    .A2(_1435_));
 sg13cmos5l_xnor2_1 _2121_ (.Y(_1444_),
    .A(_1425_),
    .B(_1427_));
 sg13cmos5l_and2_1 _2122_ (.A(_1443_),
    .B(_1444_),
    .X(_1445_));
 sg13cmos5l_xor2_1 _2123_ (.B(_1417_),
    .A(_1400_),
    .X(_1446_));
 sg13cmos5l_o21ai_1 _2124_ (.B1(_1446_),
    .Y(_1447_),
    .A1(_1428_),
    .A2(_1445_));
 sg13cmos5l_inv_1 _2125_ (.Y(_1448_),
    .A(_1447_));
 sg13cmos5l_a21oi_1 _2126_ (.A1(_1400_),
    .A2(_1417_),
    .Y(_1449_),
    .B1(_1448_));
 sg13cmos5l_xnor2_1 _2127_ (.Y(_1450_),
    .A(_1379_),
    .B(_1398_));
 sg13cmos5l_or2_1 _2128_ (.X(_1451_),
    .B(_1450_),
    .A(_1449_));
 sg13cmos5l_xnor2_1 _2129_ (.Y(_1452_),
    .A(_1358_),
    .B(_1377_));
 sg13cmos5l_a21o_1 _2130_ (.A2(_1451_),
    .A1(_1399_),
    .B1(_1452_),
    .X(_1453_));
 sg13cmos5l_o21ai_1 _2131_ (.B1(_1352_),
    .Y(_1454_),
    .A1(_1343_),
    .A2(_1353_));
 sg13cmos5l_nand2_1 _2132_ (.Y(_1455_),
    .A(net206),
    .B(\u_mds.gain_num[8] ));
 sg13cmos5l_nand2_1 _2133_ (.Y(_1456_),
    .A(_1347_),
    .B(_1350_));
 sg13cmos5l_nor2_1 _2134_ (.A(_1139_),
    .B(\u_mds.gain_num[5] ),
    .Y(_1457_));
 sg13cmos5l_and3_1 _2135_ (.X(_1458_),
    .A(net200),
    .B(\u_mds.gain_num[6] ),
    .C(_1457_));
 sg13cmos5l_a21oi_1 _2136_ (.A1(net200),
    .A2(\u_mds.gain_num[6] ),
    .Y(_1459_),
    .B1(_1457_));
 sg13cmos5l_nor2_1 _2137_ (.A(_1458_),
    .B(_1459_),
    .Y(_1460_));
 sg13cmos5l_and3_1 _2138_ (.X(_1461_),
    .A(net203),
    .B(\u_mds.gain_num[7] ),
    .C(_1460_));
 sg13cmos5l_a21oi_1 _2139_ (.A1(net203),
    .A2(\u_mds.gain_num[7] ),
    .Y(_1462_),
    .B1(_1460_));
 sg13cmos5l_nor2_1 _2140_ (.A(_1461_),
    .B(_1462_),
    .Y(_1463_));
 sg13cmos5l_nand2_1 _2141_ (.Y(_0213_),
    .A(_1456_),
    .B(_1463_));
 sg13cmos5l_xnor2_1 _2142_ (.Y(_0214_),
    .A(_1456_),
    .B(_1463_));
 sg13cmos5l_xor2_1 _2143_ (.B(_0214_),
    .A(_1455_),
    .X(_0215_));
 sg13cmos5l_nand2_1 _2144_ (.Y(_0216_),
    .A(_1454_),
    .B(_0215_));
 sg13cmos5l_nor2_1 _2145_ (.A(_1454_),
    .B(_0215_),
    .Y(_0217_));
 sg13cmos5l_xor2_1 _2146_ (.B(_0215_),
    .A(_1454_),
    .X(_0218_));
 sg13cmos5l_xnor2_1 _2147_ (.Y(_0219_),
    .A(_1341_),
    .B(_0218_));
 sg13cmos5l_o21ai_1 _2148_ (.B1(_1355_),
    .Y(_0220_),
    .A1(_1321_),
    .A2(_1356_));
 sg13cmos5l_nand2_1 _2149_ (.Y(_0221_),
    .A(_0219_),
    .B(_0220_));
 sg13cmos5l_xnor2_1 _2150_ (.Y(_0222_),
    .A(_0219_),
    .B(_0220_));
 sg13cmos5l_a21o_1 _2151_ (.A2(_1453_),
    .A1(_1378_),
    .B1(_0222_),
    .X(_0223_));
 sg13cmos5l_nand3_1 _2152_ (.B(_1453_),
    .C(_0222_),
    .A(_1378_),
    .Y(_0224_));
 sg13cmos5l_nor4_1 _2153_ (.A(\ctrl[5] ),
    .B(\ctrl[4] ),
    .C(pkt_busy),
    .D(busy_d),
    .Y(_0225_));
 sg13cmos5l_nand2b_1 _2154_ (.Y(_0226_),
    .B(net178),
    .A_N(_0225_));
 sg13cmos5l_nor2_1 _2155_ (.A(pkt_start),
    .B(_0226_),
    .Y(_0227_));
 sg13cmos5l_or2_1 _2156_ (.X(_0228_),
    .B(_0226_),
    .A(pkt_start));
 sg13cmos5l_and3_1 _2157_ (.X(_0020_),
    .A(_0223_),
    .B(_0224_),
    .C(net139));
 sg13cmos5l_o21ai_1 _2158_ (.B1(_0213_),
    .Y(_0229_),
    .A1(_1455_),
    .A2(_0214_));
 sg13cmos5l_inv_1 _2159_ (.Y(_0230_),
    .A(_0229_));
 sg13cmos5l_nand2_1 _2160_ (.Y(_0231_),
    .A(net203),
    .B(\u_mds.gain_num[8] ));
 sg13cmos5l_nor2_1 _2161_ (.A(_1139_),
    .B(\u_mds.gain_num[6] ),
    .Y(_0232_));
 sg13cmos5l_nand3_1 _2162_ (.B(\u_mds.gain_num[7] ),
    .C(_0232_),
    .A(net200),
    .Y(_0233_));
 sg13cmos5l_a21o_1 _2163_ (.A2(\u_mds.gain_num[7] ),
    .A1(net200),
    .B1(_0232_),
    .X(_0234_));
 sg13cmos5l_and2_1 _2164_ (.A(_0233_),
    .B(_0234_),
    .X(_0235_));
 sg13cmos5l_nand2b_1 _2165_ (.Y(_0236_),
    .B(_0235_),
    .A_N(_0231_));
 sg13cmos5l_xnor2_1 _2166_ (.Y(_0237_),
    .A(_0231_),
    .B(_0235_));
 sg13cmos5l_o21ai_1 _2167_ (.B1(_0237_),
    .Y(_0238_),
    .A1(_1458_),
    .A2(_1461_));
 sg13cmos5l_or3_1 _2168_ (.A(_1458_),
    .B(_1461_),
    .C(_0237_),
    .X(_0239_));
 sg13cmos5l_nand2_1 _2169_ (.Y(_0240_),
    .A(_0238_),
    .B(_0239_));
 sg13cmos5l_xor2_1 _2170_ (.B(_0240_),
    .A(_0229_),
    .X(_0241_));
 sg13cmos5l_o21ai_1 _2171_ (.B1(_0216_),
    .Y(_0242_),
    .A1(_1341_),
    .A2(_0217_));
 sg13cmos5l_nand2b_1 _2172_ (.Y(_0243_),
    .B(_0242_),
    .A_N(_0241_));
 sg13cmos5l_xor2_1 _2173_ (.B(_0242_),
    .A(_0241_),
    .X(_0244_));
 sg13cmos5l_nand3_1 _2174_ (.B(_0223_),
    .C(_0244_),
    .A(_0221_),
    .Y(_0245_));
 sg13cmos5l_a21o_1 _2175_ (.A2(_0223_),
    .A1(_0221_),
    .B1(_0244_),
    .X(_0246_));
 sg13cmos5l_and3_1 _2176_ (.X(_0021_),
    .A(net139),
    .B(_0245_),
    .C(_0246_));
 sg13cmos5l_and2_1 _2177_ (.A(_0243_),
    .B(_0246_),
    .X(_0247_));
 sg13cmos5l_nand2b_1 _2178_ (.Y(_0248_),
    .B(\lut_code[3] ),
    .A_N(\u_mds.gain_num[7] ));
 sg13cmos5l_nand2_1 _2179_ (.Y(_0249_),
    .A(net200),
    .B(\u_mds.gain_num[8] ));
 sg13cmos5l_xor2_1 _2180_ (.B(_0249_),
    .A(_0248_),
    .X(_0250_));
 sg13cmos5l_nand2_1 _2181_ (.Y(_0251_),
    .A(_0233_),
    .B(_0236_));
 sg13cmos5l_xnor2_1 _2182_ (.Y(_0252_),
    .A(_0250_),
    .B(_0251_));
 sg13cmos5l_nand2_1 _2183_ (.Y(_0253_),
    .A(_0229_),
    .B(_0239_));
 sg13cmos5l_nand2_1 _2184_ (.Y(_0254_),
    .A(_0238_),
    .B(_0253_));
 sg13cmos5l_xor2_1 _2185_ (.B(_0254_),
    .A(_0252_),
    .X(_0255_));
 sg13cmos5l_or2_1 _2186_ (.X(_0256_),
    .B(_0255_),
    .A(_0247_));
 sg13cmos5l_nand2_1 _2187_ (.Y(_0257_),
    .A(net139),
    .B(_0256_));
 sg13cmos5l_a21oi_1 _2188_ (.A1(_0247_),
    .A2(_0255_),
    .Y(_0022_),
    .B1(_0257_));
 sg13cmos5l_a22oi_1 _2189_ (.Y(_0258_),
    .B1(_0250_),
    .B2(_0251_),
    .A2(_1140_),
    .A1(\lut_code[3] ));
 sg13cmos5l_o21ai_1 _2190_ (.B1(_0258_),
    .Y(_0259_),
    .A1(_0248_),
    .A2(_0249_));
 sg13cmos5l_nor2_1 _2191_ (.A(_1458_),
    .B(_0259_),
    .Y(_0260_));
 sg13cmos5l_nand2_1 _2192_ (.Y(_0261_),
    .A(net139),
    .B(_0260_));
 sg13cmos5l_nor3_1 _2193_ (.A(_0230_),
    .B(_0240_),
    .C(_0252_),
    .Y(_0262_));
 sg13cmos5l_nor2b_1 _2194_ (.A(_0262_),
    .B_N(_0260_),
    .Y(_0263_));
 sg13cmos5l_a22oi_1 _2195_ (.Y(_0023_),
    .B1(_0263_),
    .B2(_0256_),
    .A2(_0261_),
    .A1(_0257_));
 sg13cmos5l_a21oi_1 _2196_ (.A1(_0257_),
    .A2(_0261_),
    .Y(_0024_),
    .B1(_1139_));
 sg13cmos5l_a21oi_1 _2197_ (.A1(net204),
    .A2(\u_mds.gain_num[0] ),
    .Y(_0264_),
    .B1(net430));
 sg13cmos5l_nor3_1 _2198_ (.A(_1437_),
    .B(_0228_),
    .C(_0264_),
    .Y(_0025_));
 sg13cmos5l_o21ai_1 _2199_ (.B1(net139),
    .Y(_0265_),
    .A1(_1436_),
    .A2(_1437_));
 sg13cmos5l_nor2b_1 _2200_ (.A(_0265_),
    .B_N(_1438_),
    .Y(_0026_));
 sg13cmos5l_a21oi_1 _2201_ (.A1(_1438_),
    .A2(_1439_),
    .Y(_0266_),
    .B1(_0228_));
 sg13cmos5l_nor2b_1 _2202_ (.A(_1440_),
    .B_N(_0266_),
    .Y(_0027_));
 sg13cmos5l_o21ai_1 _2203_ (.B1(net139),
    .Y(_0267_),
    .A1(_1440_),
    .A2(_1441_));
 sg13cmos5l_nor2b_1 _2204_ (.A(_0267_),
    .B_N(_1442_),
    .Y(_0028_));
 sg13cmos5l_o21ai_1 _2205_ (.B1(_0227_),
    .Y(_0268_),
    .A1(_1443_),
    .A2(_1444_));
 sg13cmos5l_nor2_1 _2206_ (.A(_1445_),
    .B(_0268_),
    .Y(_0029_));
 sg13cmos5l_nor3_1 _2207_ (.A(_1428_),
    .B(_1445_),
    .C(_1446_),
    .Y(_0269_));
 sg13cmos5l_nor3_1 _2208_ (.A(_1448_),
    .B(_0228_),
    .C(_0269_),
    .Y(_0030_));
 sg13cmos5l_nand2_1 _2209_ (.Y(_0270_),
    .A(_1451_),
    .B(net139));
 sg13cmos5l_a21oi_1 _2210_ (.A1(_1449_),
    .A2(_1450_),
    .Y(_0031_),
    .B1(_0270_));
 sg13cmos5l_nand3_1 _2211_ (.B(_1451_),
    .C(_1452_),
    .A(_1399_),
    .Y(_0271_));
 sg13cmos5l_and3_1 _2212_ (.X(_0032_),
    .A(_1453_),
    .B(net139),
    .C(_0271_));
 sg13cmos5l_nand2b_1 _2213_ (.Y(_0272_),
    .B(\u_pkt.clk_cnt[2] ),
    .A_N(\u_pkt.clk_cnt[3] ));
 sg13cmos5l_nor2_1 _2214_ (.A(\u_pkt.b_prev ),
    .B(_0272_),
    .Y(_0273_));
 sg13cmos5l_nand2b_1 _2215_ (.Y(_0274_),
    .B(\u_pkt.clk_cnt[3] ),
    .A_N(\u_pkt.clk_cnt[2] ));
 sg13cmos5l_nand2_1 _2216_ (.Y(_0275_),
    .A(_1136_),
    .B(\u_pkt.clk_cnt[3] ));
 sg13cmos5l_nor2_1 _2217_ (.A(\u_pkt.b_next ),
    .B(_0274_),
    .Y(_0276_));
 sg13cmos5l_a21oi_1 _2218_ (.A1(_0272_),
    .A2(_0274_),
    .Y(_0277_),
    .B1(\u_pkt.b_cur ));
 sg13cmos5l_mux2_1 _2219_ (.A0(_0277_),
    .A1(\u_pkt.b_cur ),
    .S(_0276_),
    .X(_0278_));
 sg13cmos5l_nor2_1 _2220_ (.A(_1133_),
    .B(pkt_start),
    .Y(_0279_));
 sg13cmos5l_nor2b_1 _2221_ (.A(\q[1] ),
    .B_N(\q[0] ),
    .Y(_0280_));
 sg13cmos5l_and2_1 _2222_ (.A(_1151_),
    .B(_0280_),
    .X(_0281_));
 sg13cmos5l_a21o_1 _2223_ (.A2(_0281_),
    .A1(_1133_),
    .B1(pkt_start),
    .X(_0282_));
 sg13cmos5l_a21oi_1 _2224_ (.A1(_1133_),
    .A2(_0281_),
    .Y(_0283_),
    .B1(pkt_start));
 sg13cmos5l_nand3b_1 _2225_ (.B(_1138_),
    .C(\u_pkt.running ),
    .Y(_0284_),
    .A_N(\u_pkt.clk_cnt[1] ));
 sg13cmos5l_nor4_1 _2226_ (.A(\ctrl[5] ),
    .B(\ctrl[4] ),
    .C(_0282_),
    .D(_0284_),
    .Y(_0285_));
 sg13cmos5l_xnor2_1 _2227_ (.Y(_0286_),
    .A(_0273_),
    .B(_0278_));
 sg13cmos5l_nand3_1 _2228_ (.B(_0279_),
    .C(_0284_),
    .A(_1151_),
    .Y(_0287_));
 sg13cmos5l_nand2_1 _2229_ (.Y(_0288_),
    .A(_1118_),
    .B(\ctrl[4] ));
 sg13cmos5l_o21ai_1 _2230_ (.B1(_0287_),
    .Y(_0289_),
    .A1(_1118_),
    .A2(\ctrl[4] ));
 sg13cmos5l_a221oi_1 _2231_ (.B2(_0286_),
    .C1(_0289_),
    .B1(_0285_),
    .A1(_1118_),
    .Y(_0290_),
    .A2(\ctrl[4] ));
 sg13cmos5l_o21ai_1 _2232_ (.B1(net178),
    .Y(_0291_),
    .A1(net205),
    .A2(_0287_));
 sg13cmos5l_nor2_1 _2233_ (.A(_0290_),
    .B(_0291_),
    .Y(_0033_));
 sg13cmos5l_nor2_1 _2234_ (.A(_1136_),
    .B(_0274_),
    .Y(_0292_));
 sg13cmos5l_nor2_1 _2235_ (.A(\u_pkt.b_cur ),
    .B(_0292_),
    .Y(_0293_));
 sg13cmos5l_o21ai_1 _2236_ (.B1(_0293_),
    .Y(_0294_),
    .A1(_1137_),
    .A2(_0272_));
 sg13cmos5l_a21oi_1 _2237_ (.A1(_0285_),
    .A2(_0294_),
    .Y(_0295_),
    .B1(_0289_));
 sg13cmos5l_o21ai_1 _2238_ (.B1(net178),
    .Y(_0296_),
    .A1(\lut_code[1] ),
    .A2(_0287_));
 sg13cmos5l_nor2_1 _2239_ (.A(_0295_),
    .B(_0296_),
    .Y(_0034_));
 sg13cmos5l_o21ai_1 _2240_ (.B1(_0275_),
    .Y(_0297_),
    .A1(\u_pkt.b_prev ),
    .A2(\u_pkt.clk_cnt[2] ));
 sg13cmos5l_a21oi_1 _2241_ (.A1(_0274_),
    .A2(_0297_),
    .Y(_0298_),
    .B1(_0277_));
 sg13cmos5l_a21oi_1 _2242_ (.A1(_0285_),
    .A2(_0298_),
    .Y(_0299_),
    .B1(_0289_));
 sg13cmos5l_o21ai_1 _2243_ (.B1(net178),
    .Y(_0300_),
    .A1(net202),
    .A2(_0287_));
 sg13cmos5l_nor2_1 _2244_ (.A(_0299_),
    .B(_0300_),
    .Y(_0035_));
 sg13cmos5l_nand2b_1 _2245_ (.Y(_0301_),
    .B(_0285_),
    .A_N(\u_pkt.b_cur ));
 sg13cmos5l_nand3_1 _2246_ (.B(_0288_),
    .C(_0301_),
    .A(_0287_),
    .Y(_0302_));
 sg13cmos5l_o21ai_1 _2247_ (.B1(_0302_),
    .Y(_0303_),
    .A1(\lut_code[3] ),
    .A2(_0287_));
 sg13cmos5l_nor2_1 _2248_ (.A(net162),
    .B(_0303_),
    .Y(_0036_));
 sg13cmos5l_nand2_1 _2249_ (.Y(_0304_),
    .A(\u_pkt.clk_cnt[2] ),
    .B(\u_pkt.clk_cnt[1] ));
 sg13cmos5l_nand3_1 _2250_ (.B(\u_pkt.clk_cnt[3] ),
    .C(\u_pkt.clk_cnt[0] ),
    .A(\u_pkt.running ),
    .Y(_0305_));
 sg13cmos5l_nor2_1 _2251_ (.A(\u_pkt.pre_cnt[0] ),
    .B(\u_pkt.pre_cnt[1] ),
    .Y(_0306_));
 sg13cmos5l_o21ai_1 _2252_ (.B1(_0306_),
    .Y(_0307_),
    .A1(_0304_),
    .A2(_0305_));
 sg13cmos5l_inv_1 _2253_ (.Y(_0308_),
    .A(_0307_));
 sg13cmos5l_nor2_1 _2254_ (.A(\u_pkt.aa_idx[1] ),
    .B(net199),
    .Y(_0309_));
 sg13cmos5l_or2_1 _2255_ (.X(_0310_),
    .B(\u_pkt.aa_idx[1] ),
    .A(net196));
 sg13cmos5l_nand2b_1 _2256_ (.Y(_0311_),
    .B(_0309_),
    .A_N(net196));
 sg13cmos5l_nand2_1 _2257_ (.Y(_0312_),
    .A(\u_pkt.aa_idx[1] ),
    .B(net199));
 sg13cmos5l_nand2_1 _2258_ (.Y(_0313_),
    .A(net194),
    .B(_0311_));
 sg13cmos5l_nor2_1 _2259_ (.A(net198),
    .B(_0309_),
    .Y(_0314_));
 sg13cmos5l_o21ai_1 _2260_ (.B1(_0313_),
    .Y(_0315_),
    .A1(net194),
    .A2(_0314_));
 sg13cmos5l_and2_1 _2261_ (.A(_0312_),
    .B(_0315_),
    .X(_0316_));
 sg13cmos5l_nand3b_1 _2262_ (.B(net193),
    .C(\u_pkt.running ),
    .Y(_0317_),
    .A_N(\u_pkt.bit_idx[5] ));
 sg13cmos5l_nor2b_1 _2263_ (.A(\u_pkt.aa_idx[1] ),
    .B_N(net199),
    .Y(_0318_));
 sg13cmos5l_and2_1 _2264_ (.A(\u_pkt.bit_idx[7] ),
    .B(\u_pkt.bit_idx[6] ),
    .X(_0319_));
 sg13cmos5l_nand2_1 _2265_ (.Y(_0320_),
    .A(_0318_),
    .B(_0319_));
 sg13cmos5l_or3_1 _2266_ (.A(_0316_),
    .B(_0317_),
    .C(_0320_),
    .X(_0321_));
 sg13cmos5l_nor2_1 _2267_ (.A(_1133_),
    .B(net162),
    .Y(_0163_));
 sg13cmos5l_o21ai_1 _2268_ (.B1(pkt_busy),
    .Y(_0322_),
    .A1(_0308_),
    .A2(_0321_));
 sg13cmos5l_a21oi_1 _2269_ (.A1(_0283_),
    .A2(_0322_),
    .Y(_0037_),
    .B1(net163));
 sg13cmos5l_nor2_1 _2270_ (.A(_1133_),
    .B(_0308_),
    .Y(_0323_));
 sg13cmos5l_nand2_1 _2271_ (.Y(_0324_),
    .A(pkt_busy),
    .B(_0307_));
 sg13cmos5l_nand2_1 _2272_ (.Y(_0325_),
    .A(net178),
    .B(_0283_));
 sg13cmos5l_inv_1 _2273_ (.Y(_0326_),
    .A(net132));
 sg13cmos5l_xor2_1 _2274_ (.B(_0324_),
    .A(net199),
    .X(_0327_));
 sg13cmos5l_nor2_1 _2275_ (.A(net132),
    .B(_0327_),
    .Y(_0038_));
 sg13cmos5l_a21oi_1 _2276_ (.A1(net199),
    .A2(_0323_),
    .Y(_0328_),
    .B1(\u_pkt.aa_idx[1] ));
 sg13cmos5l_nor2_1 _2277_ (.A(_0312_),
    .B(_0324_),
    .Y(_0329_));
 sg13cmos5l_nor3_1 _2278_ (.A(net132),
    .B(_0328_),
    .C(_0329_),
    .Y(_0039_));
 sg13cmos5l_nor2_1 _2279_ (.A(net196),
    .B(_0329_),
    .Y(_0330_));
 sg13cmos5l_nand2_1 _2280_ (.Y(_0331_),
    .A(net198),
    .B(\u_pkt.aa_idx[1] ));
 sg13cmos5l_and2_1 _2281_ (.A(net196),
    .B(_0329_),
    .X(_0332_));
 sg13cmos5l_nor3_1 _2282_ (.A(net133),
    .B(_0330_),
    .C(_0332_),
    .Y(_0040_));
 sg13cmos5l_nor2_1 _2283_ (.A(net195),
    .B(_0332_),
    .Y(_0333_));
 sg13cmos5l_and2_1 _2284_ (.A(net195),
    .B(_0332_),
    .X(_0334_));
 sg13cmos5l_nor3_1 _2285_ (.A(net133),
    .B(_0333_),
    .C(_0334_),
    .Y(_0041_));
 sg13cmos5l_nor2_1 _2286_ (.A(net193),
    .B(_0334_),
    .Y(_0335_));
 sg13cmos5l_nand2_1 _2287_ (.Y(_0336_),
    .A(net193),
    .B(net195));
 sg13cmos5l_and2_1 _2288_ (.A(net193),
    .B(_0334_),
    .X(_0337_));
 sg13cmos5l_nor3_1 _2289_ (.A(net133),
    .B(_0335_),
    .C(_0337_),
    .Y(_0042_));
 sg13cmos5l_nor2_1 _2290_ (.A(\u_pkt.bit_idx[5] ),
    .B(_0337_),
    .Y(_0338_));
 sg13cmos5l_and2_1 _2291_ (.A(\u_pkt.bit_idx[5] ),
    .B(_0337_),
    .X(_0339_));
 sg13cmos5l_nor3_1 _2292_ (.A(net133),
    .B(_0338_),
    .C(_0339_),
    .Y(_0043_));
 sg13cmos5l_nor2_1 _2293_ (.A(\u_pkt.bit_idx[6] ),
    .B(_0339_),
    .Y(_0340_));
 sg13cmos5l_and2_1 _2294_ (.A(\u_pkt.bit_idx[6] ),
    .B(_0339_),
    .X(_0341_));
 sg13cmos5l_nor3_1 _2295_ (.A(net133),
    .B(_0340_),
    .C(_0341_),
    .Y(_0044_));
 sg13cmos5l_a21oi_1 _2296_ (.A1(_0319_),
    .A2(_0339_),
    .Y(_0342_),
    .B1(net133));
 sg13cmos5l_o21ai_1 _2297_ (.B1(_0342_),
    .Y(_0343_),
    .A1(\u_pkt.bit_idx[7] ),
    .A2(_0341_));
 sg13cmos5l_inv_1 _2298_ (.Y(_0045_),
    .A(_0343_));
 sg13cmos5l_nor3_1 _2299_ (.A(_1132_),
    .B(_1133_),
    .C(_1138_),
    .Y(_0344_));
 sg13cmos5l_a21oi_1 _2300_ (.A1(\u_pkt.running ),
    .A2(pkt_busy),
    .Y(_0345_),
    .B1(net435));
 sg13cmos5l_nor3_1 _2301_ (.A(net132),
    .B(_0344_),
    .C(_0345_),
    .Y(_0046_));
 sg13cmos5l_and2_1 _2302_ (.A(\u_pkt.clk_cnt[1] ),
    .B(_0344_),
    .X(_0346_));
 sg13cmos5l_nor2_1 _2303_ (.A(\u_pkt.clk_cnt[1] ),
    .B(_0344_),
    .Y(_0347_));
 sg13cmos5l_nor3_1 _2304_ (.A(net132),
    .B(_0346_),
    .C(_0347_),
    .Y(_0047_));
 sg13cmos5l_nor2b_1 _2305_ (.A(_0304_),
    .B_N(_0344_),
    .Y(_0348_));
 sg13cmos5l_nor2_1 _2306_ (.A(\u_pkt.clk_cnt[2] ),
    .B(_0346_),
    .Y(_0349_));
 sg13cmos5l_nor3_1 _2307_ (.A(net132),
    .B(_0348_),
    .C(_0349_),
    .Y(_0048_));
 sg13cmos5l_o21ai_1 _2308_ (.B1(_0326_),
    .Y(_0350_),
    .A1(\u_pkt.clk_cnt[3] ),
    .A2(_0348_));
 sg13cmos5l_a21oi_1 _2309_ (.A1(\u_pkt.clk_cnt[3] ),
    .A2(_0348_),
    .Y(_0049_),
    .B1(_0350_));
 sg13cmos5l_o21ai_1 _2310_ (.B1(_0326_),
    .Y(_0351_),
    .A1(\u_pkt.b_cur ),
    .A2(_0324_));
 sg13cmos5l_a21oi_1 _2311_ (.A1(_1137_),
    .A2(_0324_),
    .Y(_0050_),
    .B1(_0351_));
 sg13cmos5l_o21ai_1 _2312_ (.B1(_0326_),
    .Y(_0352_),
    .A1(\u_pkt.b_cur ),
    .A2(_0323_));
 sg13cmos5l_a21oi_1 _2313_ (.A1(_1136_),
    .A2(_0323_),
    .Y(_0051_),
    .B1(_0352_));
 sg13cmos5l_or2_1 _2314_ (.X(_0353_),
    .B(net193),
    .A(\u_pkt.bit_idx[5] ));
 sg13cmos5l_or2_1 _2315_ (.X(_0354_),
    .B(net195),
    .A(net193));
 sg13cmos5l_nor2_1 _2316_ (.A(\u_pkt.bit_idx[5] ),
    .B(_0354_),
    .Y(_0355_));
 sg13cmos5l_nor2_1 _2317_ (.A(\u_pkt.bit_idx[7] ),
    .B(\u_pkt.bit_idx[6] ),
    .Y(_0356_));
 sg13cmos5l_nand2b_1 _2318_ (.Y(_0357_),
    .B(\u_pkt.aa_idx[1] ),
    .A_N(net199));
 sg13cmos5l_nor2b_1 _2319_ (.A(_0318_),
    .B_N(_0357_),
    .Y(_0358_));
 sg13cmos5l_nand2b_1 _2320_ (.Y(_0359_),
    .B(_0357_),
    .A_N(_0318_));
 sg13cmos5l_o21ai_1 _2321_ (.B1(net195),
    .Y(_0360_),
    .A1(net197),
    .A2(_0359_));
 sg13cmos5l_a21oi_1 _2322_ (.A1(net197),
    .A2(_0318_),
    .Y(_0361_),
    .B1(_0360_));
 sg13cmos5l_nand2_1 _2323_ (.Y(_0362_),
    .A(_0336_),
    .B(_0354_));
 sg13cmos5l_a21oi_1 _2324_ (.A1(net198),
    .A2(_0357_),
    .Y(_0363_),
    .B1(_0314_));
 sg13cmos5l_nor2_1 _2325_ (.A(_0361_),
    .B(_0362_),
    .Y(_0364_));
 sg13cmos5l_o21ai_1 _2326_ (.B1(_0364_),
    .Y(_0365_),
    .A1(net194),
    .A2(_0363_));
 sg13cmos5l_nand2_1 _2327_ (.Y(_0366_),
    .A(\u_pkt.bit_idx[5] ),
    .B(_0354_));
 sg13cmos5l_a21oi_1 _2328_ (.A1(\u_pkt.bit_idx[5] ),
    .A2(_0354_),
    .Y(_0367_),
    .B1(\u_pkt.bit_idx[6] ));
 sg13cmos5l_nand2_1 _2329_ (.Y(_0368_),
    .A(_0356_),
    .B(_0366_));
 sg13cmos5l_a21oi_1 _2330_ (.A1(_0316_),
    .A2(_0362_),
    .Y(_0369_),
    .B1(_0368_));
 sg13cmos5l_xor2_1 _2331_ (.B(_0367_),
    .A(\u_pkt.bit_idx[7] ),
    .X(_0370_));
 sg13cmos5l_xnor2_1 _2332_ (.Y(_0371_),
    .A(\u_pkt.bit_idx[6] ),
    .B(_0366_));
 sg13cmos5l_nand2b_1 _2333_ (.Y(_0372_),
    .B(net196),
    .A_N(\u_pkt.aa_idx[0] ));
 sg13cmos5l_nand3_1 _2334_ (.B(_0312_),
    .C(_0372_),
    .A(net194),
    .Y(_0373_));
 sg13cmos5l_nor2_1 _2335_ (.A(net194),
    .B(_0309_),
    .Y(_0374_));
 sg13cmos5l_nor2_1 _2336_ (.A(_0362_),
    .B(_0374_),
    .Y(_0375_));
 sg13cmos5l_nor2b_1 _2337_ (.A(_0355_),
    .B_N(_0366_),
    .Y(_0376_));
 sg13cmos5l_nand2b_1 _2338_ (.Y(_0377_),
    .B(_0366_),
    .A_N(_0355_));
 sg13cmos5l_nand3_1 _2339_ (.B(_0357_),
    .C(_0372_),
    .A(net193),
    .Y(_0378_));
 sg13cmos5l_nand4_1 _2340_ (.B(_0354_),
    .C(_0360_),
    .A(_0336_),
    .Y(_0379_),
    .D(_0378_));
 sg13cmos5l_nand2b_1 _2341_ (.Y(_0380_),
    .B(net194),
    .A_N(net199));
 sg13cmos5l_o21ai_1 _2342_ (.B1(_0380_),
    .Y(_0381_),
    .A1(net194),
    .A2(\u_pkt.aa_idx[1] ));
 sg13cmos5l_nand3_1 _2343_ (.B(_0362_),
    .C(_0381_),
    .A(_0311_),
    .Y(_0382_));
 sg13cmos5l_nor2_1 _2344_ (.A(net197),
    .B(_0318_),
    .Y(_0383_));
 sg13cmos5l_a21oi_1 _2345_ (.A1(net197),
    .A2(_0357_),
    .Y(_0384_),
    .B1(_0383_));
 sg13cmos5l_nor2_1 _2346_ (.A(\u_pkt.bit_idx[4] ),
    .B(_0384_),
    .Y(_0385_));
 sg13cmos5l_a21oi_1 _2347_ (.A1(net196),
    .A2(_0309_),
    .Y(_0386_),
    .B1(net195));
 sg13cmos5l_nor3_1 _2348_ (.A(_0362_),
    .B(_0385_),
    .C(_0386_),
    .Y(_0387_));
 sg13cmos5l_nand2_1 _2349_ (.Y(_0388_),
    .A(net196),
    .B(\u_pkt.aa_idx[0] ));
 sg13cmos5l_or2_1 _2350_ (.X(_0389_),
    .B(_0388_),
    .A(_0354_));
 sg13cmos5l_o21ai_1 _2351_ (.B1(_0389_),
    .Y(_0390_),
    .A1(_0311_),
    .A2(_0336_));
 sg13cmos5l_nor2_1 _2352_ (.A(net193),
    .B(_0318_),
    .Y(_0391_));
 sg13cmos5l_o21ai_1 _2353_ (.B1(_0354_),
    .Y(_0392_),
    .A1(_0374_),
    .A2(_0391_));
 sg13cmos5l_a21oi_1 _2354_ (.A1(_0358_),
    .A2(_0362_),
    .Y(_0393_),
    .B1(net198));
 sg13cmos5l_nor3_1 _2355_ (.A(_0376_),
    .B(_0387_),
    .C(_0390_),
    .Y(_0394_));
 sg13cmos5l_a22oi_1 _2356_ (.Y(_0395_),
    .B1(_0373_),
    .B2(_0375_),
    .A2(_0331_),
    .A1(\u_pkt.bit_idx[5] ));
 sg13cmos5l_o21ai_1 _2357_ (.B1(_0371_),
    .Y(_0396_),
    .A1(_0377_),
    .A2(_0395_));
 sg13cmos5l_or2_1 _2358_ (.X(_0397_),
    .B(_0396_),
    .A(_0394_));
 sg13cmos5l_a21oi_1 _2359_ (.A1(_0392_),
    .A2(_0393_),
    .Y(_0398_),
    .B1(_0376_));
 sg13cmos5l_nand3_1 _2360_ (.B(_0379_),
    .C(_0382_),
    .A(_0376_),
    .Y(_0399_));
 sg13cmos5l_nor2_1 _2361_ (.A(_0371_),
    .B(_0398_),
    .Y(_0400_));
 sg13cmos5l_a21oi_1 _2362_ (.A1(net194),
    .A2(_0312_),
    .Y(_0401_),
    .B1(_0363_));
 sg13cmos5l_nor2_1 _2363_ (.A(_0362_),
    .B(_0401_),
    .Y(_0402_));
 sg13cmos5l_o21ai_1 _2364_ (.B1(_0402_),
    .Y(_0403_),
    .A1(_0331_),
    .A2(_0380_));
 sg13cmos5l_o21ai_1 _2365_ (.B1(_0386_),
    .Y(_0404_),
    .A1(net196),
    .A2(_0312_));
 sg13cmos5l_nand3_1 _2366_ (.B(_0310_),
    .C(_0372_),
    .A(net195),
    .Y(_0405_));
 sg13cmos5l_nand3_1 _2367_ (.B(_0404_),
    .C(_0405_),
    .A(_0362_),
    .Y(_0406_));
 sg13cmos5l_nand3_1 _2368_ (.B(_0403_),
    .C(_0406_),
    .A(_0377_),
    .Y(_0407_));
 sg13cmos5l_o21ai_1 _2369_ (.B1(_0376_),
    .Y(_0408_),
    .A1(net198),
    .A2(_0353_));
 sg13cmos5l_nand2_1 _2370_ (.Y(_0409_),
    .A(_0407_),
    .B(_0408_));
 sg13cmos5l_a21oi_1 _2371_ (.A1(_0399_),
    .A2(_0400_),
    .Y(_0410_),
    .B1(_0370_));
 sg13cmos5l_a22oi_1 _2372_ (.Y(_0411_),
    .B1(_0410_),
    .B2(_0397_),
    .A2(_0409_),
    .A1(_0370_));
 sg13cmos5l_a22oi_1 _2373_ (.Y(_0412_),
    .B1(_0356_),
    .B2(_0366_),
    .A2(_0353_),
    .A1(_0319_));
 sg13cmos5l_o21ai_1 _2374_ (.B1(_0412_),
    .Y(_0413_),
    .A1(\u_pkt.wlfsr[0] ),
    .A2(_0411_));
 sg13cmos5l_a21oi_1 _2375_ (.A1(\u_pkt.wlfsr[0] ),
    .A2(_0411_),
    .Y(_0414_),
    .B1(_0413_));
 sg13cmos5l_a221oi_1 _2376_ (.B2(_0369_),
    .C1(_0414_),
    .B1(_0365_),
    .A1(_0355_),
    .Y(_0415_),
    .A2(_0356_));
 sg13cmos5l_nand3b_1 _2377_ (.B(_0355_),
    .C(_0356_),
    .Y(_0416_),
    .A_N(net199));
 sg13cmos5l_nor2_1 _2378_ (.A(_0324_),
    .B(_0415_),
    .Y(_0417_));
 sg13cmos5l_a22oi_1 _2379_ (.Y(_0418_),
    .B1(_0416_),
    .B2(_0417_),
    .A2(_0324_),
    .A1(\u_pkt.b_next ));
 sg13cmos5l_nor2_1 _2380_ (.A(net132),
    .B(_0418_),
    .Y(_0052_));
 sg13cmos5l_nor2b_1 _2381_ (.A(_0324_),
    .B_N(_0412_),
    .Y(_0419_));
 sg13cmos5l_nand2_1 _2382_ (.Y(_0420_),
    .A(_0323_),
    .B(_0412_));
 sg13cmos5l_nand3_1 _2383_ (.B(_0283_),
    .C(_0420_),
    .A(\u_pkt.wlfsr[0] ),
    .Y(_0421_));
 sg13cmos5l_a21oi_1 _2384_ (.A1(_1116_),
    .A2(\chan_sel[0] ),
    .Y(_0422_),
    .B1(_0283_));
 sg13cmos5l_nand2_1 _2385_ (.Y(_0423_),
    .A(\u_pkt.wlfsr[1] ),
    .B(_0283_));
 sg13cmos5l_o21ai_1 _2386_ (.B1(_0421_),
    .Y(_0424_),
    .A1(_0420_),
    .A2(_0423_));
 sg13cmos5l_o21ai_1 _2387_ (.B1(net179),
    .Y(_0425_),
    .A1(_0422_),
    .A2(_0424_));
 sg13cmos5l_inv_1 _2388_ (.Y(_0053_),
    .A(_0425_));
 sg13cmos5l_nand3_1 _2389_ (.B(_0283_),
    .C(net131),
    .A(\u_pkt.wlfsr[2] ),
    .Y(_0426_));
 sg13cmos5l_o21ai_1 _2390_ (.B1(_0282_),
    .Y(_0427_),
    .A1(\chan_sel[1] ),
    .A2(\chan_sel[0] ));
 sg13cmos5l_o21ai_1 _2391_ (.B1(_0427_),
    .Y(_0428_),
    .A1(net131),
    .A2(_0423_));
 sg13cmos5l_nand2b_1 _2392_ (.Y(_0429_),
    .B(_0426_),
    .A_N(_0428_));
 sg13cmos5l_and2_1 _2393_ (.A(net179),
    .B(_0429_),
    .X(_0054_));
 sg13cmos5l_nand2_1 _2394_ (.Y(_0430_),
    .A(net442),
    .B(_0420_));
 sg13cmos5l_xor2_1 _2395_ (.B(\u_pkt.wlfsr[0] ),
    .A(\u_pkt.wlfsr[3] ),
    .X(_0431_));
 sg13cmos5l_a21oi_1 _2396_ (.A1(net131),
    .A2(_0431_),
    .Y(_0432_),
    .B1(_0282_));
 sg13cmos5l_a21oi_1 _2397_ (.A1(_0430_),
    .A2(_0432_),
    .Y(_0055_),
    .B1(net163));
 sg13cmos5l_o21ai_1 _2398_ (.B1(_0326_),
    .Y(_0433_),
    .A1(\u_pkt.wlfsr[3] ),
    .A2(net131));
 sg13cmos5l_a21oi_1 _2399_ (.A1(_1135_),
    .A2(net131),
    .Y(_0056_),
    .B1(_0433_));
 sg13cmos5l_o21ai_1 _2400_ (.B1(_0326_),
    .Y(_0434_),
    .A1(\u_pkt.wlfsr[4] ),
    .A2(net131));
 sg13cmos5l_a21oi_1 _2401_ (.A1(_1134_),
    .A2(_0419_),
    .Y(_0057_),
    .B1(_0434_));
 sg13cmos5l_nand2_1 _2402_ (.Y(_0435_),
    .A(net432),
    .B(_0420_));
 sg13cmos5l_a21oi_1 _2403_ (.A1(\u_pkt.wlfsr[6] ),
    .A2(net131),
    .Y(_0436_),
    .B1(_0282_));
 sg13cmos5l_a21oi_1 _2404_ (.A1(_0435_),
    .A2(_0436_),
    .Y(_0058_),
    .B1(net163));
 sg13cmos5l_nand2_1 _2405_ (.Y(_0437_),
    .A(net441),
    .B(_0420_));
 sg13cmos5l_a21oi_1 _2406_ (.A1(\u_pkt.wlfsr[0] ),
    .A2(net131),
    .Y(_0438_),
    .B1(_0282_));
 sg13cmos5l_a21oi_1 _2407_ (.A1(_0437_),
    .A2(_0438_),
    .Y(_0059_),
    .B1(net163));
 sg13cmos5l_o21ai_1 _2408_ (.B1(\u_pkt.pre_cnt[1] ),
    .Y(_0439_),
    .A1(_1133_),
    .A2(\u_pkt.pre_cnt[0] ));
 sg13cmos5l_a21oi_1 _2409_ (.A1(_0283_),
    .A2(_0439_),
    .Y(_0060_),
    .B1(net162));
 sg13cmos5l_nand2_1 _2410_ (.Y(_0440_),
    .A(_1133_),
    .B(\u_pkt.pre_cnt[0] ));
 sg13cmos5l_nand3b_1 _2411_ (.B(\u_pkt.pre_cnt[1] ),
    .C(pkt_busy),
    .Y(_0441_),
    .A_N(\u_pkt.pre_cnt[0] ));
 sg13cmos5l_a21oi_1 _2412_ (.A1(_0440_),
    .A2(_0441_),
    .Y(_0061_),
    .B1(net132));
 sg13cmos5l_nand3b_1 _2413_ (.B(\u_pkt.pre_cnt[0] ),
    .C(pkt_busy),
    .Y(_0442_),
    .A_N(\u_pkt.pre_cnt[1] ));
 sg13cmos5l_o21ai_1 _2414_ (.B1(_0326_),
    .Y(_0443_),
    .A1(_0321_),
    .A2(_0324_));
 sg13cmos5l_a21oi_1 _2415_ (.A1(_1132_),
    .A2(_0442_),
    .Y(_0062_),
    .B1(_0443_));
 sg13cmos5l_nand2b_1 _2416_ (.Y(_0444_),
    .B(net192),
    .A_N(\u_pll.cbit[0] ));
 sg13cmos5l_o21ai_1 _2417_ (.B1(net166),
    .Y(_0445_),
    .A1(_1130_),
    .A2(_0444_));
 sg13cmos5l_nand3_1 _2418_ (.B(\pll_coarse[1] ),
    .C(\pll_coarse[0] ),
    .A(\pll_coarse[2] ),
    .Y(_0446_));
 sg13cmos5l_nor2_1 _2419_ (.A(_1131_),
    .B(_0446_),
    .Y(_0447_));
 sg13cmos5l_nand3_1 _2420_ (.B(\pll_coarse[5] ),
    .C(_0447_),
    .A(\pll_coarse[4] ),
    .Y(_0448_));
 sg13cmos5l_nand2b_1 _2421_ (.Y(_0449_),
    .B(\phi[9] ),
    .A_N(\phi[10] ));
 sg13cmos5l_nor2b_1 _2422_ (.A(\phi[9] ),
    .B_N(\phi[10] ),
    .Y(_0450_));
 sg13cmos5l_xnor2_1 _2423_ (.Y(_0451_),
    .A(\phi[10] ),
    .B(\phi[9] ));
 sg13cmos5l_nand2_1 _2424_ (.Y(_0452_),
    .A(\r_ndiv[7] ),
    .B(net153));
 sg13cmos5l_and2_1 _2425_ (.A(\phi[7] ),
    .B(_0452_),
    .X(_0453_));
 sg13cmos5l_o21ai_1 _2426_ (.B1(_1145_),
    .Y(_0454_),
    .A1(\phi[8] ),
    .A2(_0453_));
 sg13cmos5l_nand2_1 _2427_ (.Y(_0455_),
    .A(\r_ndiv[6] ),
    .B(net153));
 sg13cmos5l_nand2_1 _2428_ (.Y(_0456_),
    .A(\phi[6] ),
    .B(_0455_));
 sg13cmos5l_nor2_1 _2429_ (.A(\phi[7] ),
    .B(_0452_),
    .Y(_0457_));
 sg13cmos5l_o21ai_1 _2430_ (.B1(_0456_),
    .Y(_0458_),
    .A1(_0453_),
    .A2(_0457_));
 sg13cmos5l_or3_1 _2431_ (.A(_0453_),
    .B(_0456_),
    .C(_0457_),
    .X(_0459_));
 sg13cmos5l_nand2_1 _2432_ (.Y(_0460_),
    .A(\r_ndiv[5] ),
    .B(net153));
 sg13cmos5l_xor2_1 _2433_ (.B(_0455_),
    .A(\phi[6] ),
    .X(_0461_));
 sg13cmos5l_and3_1 _2434_ (.X(_0462_),
    .A(\phi[5] ),
    .B(_0460_),
    .C(_0461_));
 sg13cmos5l_a21oi_1 _2435_ (.A1(\phi[5] ),
    .A2(_0460_),
    .Y(_0463_),
    .B1(_0461_));
 sg13cmos5l_inv_1 _2436_ (.Y(_0464_),
    .A(_0463_));
 sg13cmos5l_nand2_1 _2437_ (.Y(_0465_),
    .A(\r_ndiv[0] ),
    .B(net153));
 sg13cmos5l_or2_1 _2438_ (.X(_0466_),
    .B(_0465_),
    .A(\phi[0] ));
 sg13cmos5l_nand2_1 _2439_ (.Y(_0467_),
    .A(\r_ndiv[1] ),
    .B(net153));
 sg13cmos5l_xnor2_1 _2440_ (.Y(_0468_),
    .A(\u_pll.g_s2[3] ),
    .B(\u_pll.b_now[4] ));
 sg13cmos5l_xnor2_1 _2441_ (.Y(_0469_),
    .A(\u_pll.g_s2[2] ),
    .B(_0468_));
 sg13cmos5l_inv_1 _2442_ (.Y(_0470_),
    .A(_0469_));
 sg13cmos5l_xnor2_1 _2443_ (.Y(_0471_),
    .A(\u_pll.g_s2[1] ),
    .B(_0469_));
 sg13cmos5l_xor2_1 _2444_ (.B(_0471_),
    .A(\u_pll.g_s2[0] ),
    .X(_0472_));
 sg13cmos5l_nor2_1 _2445_ (.A(\u_pll.b_prev[1] ),
    .B(_0471_),
    .Y(_0473_));
 sg13cmos5l_inv_1 _2446_ (.Y(_0474_),
    .A(_0473_));
 sg13cmos5l_xnor2_1 _2447_ (.Y(_0475_),
    .A(\u_pll.b_prev[1] ),
    .B(_0471_));
 sg13cmos5l_a21o_1 _2448_ (.A2(_0472_),
    .A1(\u_pll.b_prev[0] ),
    .B1(_0475_),
    .X(_0476_));
 sg13cmos5l_nand3_1 _2449_ (.B(_0472_),
    .C(_0475_),
    .A(\u_pll.b_prev[0] ),
    .Y(_0477_));
 sg13cmos5l_nand3_1 _2450_ (.B(_0476_),
    .C(_0477_),
    .A(_0467_),
    .Y(_0478_));
 sg13cmos5l_a21o_1 _2451_ (.A2(_0477_),
    .A1(_0476_),
    .B1(_0467_),
    .X(_0479_));
 sg13cmos5l_nand3_1 _2452_ (.B(_0478_),
    .C(_0479_),
    .A(\phi[1] ),
    .Y(_0480_));
 sg13cmos5l_a21o_1 _2453_ (.A2(_0479_),
    .A1(_0478_),
    .B1(\phi[1] ),
    .X(_0481_));
 sg13cmos5l_nand3_1 _2454_ (.B(_0480_),
    .C(_0481_),
    .A(_0466_),
    .Y(_0482_));
 sg13cmos5l_xor2_1 _2455_ (.B(_0472_),
    .A(\u_pll.b_prev[0] ),
    .X(_0483_));
 sg13cmos5l_xor2_1 _2456_ (.B(_0465_),
    .A(\phi[0] ),
    .X(_0484_));
 sg13cmos5l_nor2_1 _2457_ (.A(_0483_),
    .B(_0484_),
    .Y(_0485_));
 sg13cmos5l_inv_1 _2458_ (.Y(_0486_),
    .A(_0485_));
 sg13cmos5l_xor2_1 _2459_ (.B(_0484_),
    .A(_0483_),
    .X(_0487_));
 sg13cmos5l_a21o_1 _2460_ (.A2(_0481_),
    .A1(_0480_),
    .B1(_0466_),
    .X(_0488_));
 sg13cmos5l_nand3_1 _2461_ (.B(_0486_),
    .C(_0488_),
    .A(_0482_),
    .Y(_0489_));
 sg13cmos5l_a21o_1 _2462_ (.A2(_0488_),
    .A1(_0482_),
    .B1(_0486_),
    .X(_0490_));
 sg13cmos5l_and2_1 _2463_ (.A(_0489_),
    .B(_0490_),
    .X(_0491_));
 sg13cmos5l_nand3b_1 _2464_ (.B(_0489_),
    .C(_0490_),
    .Y(_0492_),
    .A_N(_0487_));
 sg13cmos5l_nand2_1 _2465_ (.Y(_0493_),
    .A(\r_ndiv[2] ),
    .B(net153));
 sg13cmos5l_nor2_1 _2466_ (.A(\u_pll.b_prev[2] ),
    .B(_0470_),
    .Y(_0494_));
 sg13cmos5l_xnor2_1 _2467_ (.Y(_0495_),
    .A(\u_pll.b_prev[2] ),
    .B(_0469_));
 sg13cmos5l_inv_1 _2468_ (.Y(_0496_),
    .A(_0495_));
 sg13cmos5l_a21oi_1 _2469_ (.A1(_0474_),
    .A2(_0476_),
    .Y(_0497_),
    .B1(_0496_));
 sg13cmos5l_and3_1 _2470_ (.X(_0498_),
    .A(_0474_),
    .B(_0476_),
    .C(_0496_));
 sg13cmos5l_nor2_1 _2471_ (.A(_0497_),
    .B(_0498_),
    .Y(_0499_));
 sg13cmos5l_and2_1 _2472_ (.A(_0493_),
    .B(_0499_),
    .X(_0500_));
 sg13cmos5l_xor2_1 _2473_ (.B(_0499_),
    .A(_0493_),
    .X(_0501_));
 sg13cmos5l_xnor2_1 _2474_ (.Y(_0502_),
    .A(\phi[2] ),
    .B(_0501_));
 sg13cmos5l_nand2_1 _2475_ (.Y(_0503_),
    .A(_0478_),
    .B(_0480_));
 sg13cmos5l_nor2b_1 _2476_ (.A(_0502_),
    .B_N(_0503_),
    .Y(_0504_));
 sg13cmos5l_nand2b_1 _2477_ (.Y(_0505_),
    .B(_0503_),
    .A_N(_0502_));
 sg13cmos5l_xor2_1 _2478_ (.B(_0503_),
    .A(_0502_),
    .X(_0506_));
 sg13cmos5l_a21o_1 _2479_ (.A2(_0492_),
    .A1(_0482_),
    .B1(_0506_),
    .X(_0507_));
 sg13cmos5l_a21oi_1 _2480_ (.A1(\phi[2] ),
    .A2(_0501_),
    .Y(_0508_),
    .B1(_0500_));
 sg13cmos5l_inv_1 _2481_ (.Y(_0509_),
    .A(_0508_));
 sg13cmos5l_nand2_1 _2482_ (.Y(_0510_),
    .A(\r_ndiv[3] ),
    .B(net153));
 sg13cmos5l_nor2_1 _2483_ (.A(_0494_),
    .B(_0497_),
    .Y(_0511_));
 sg13cmos5l_or2_1 _2484_ (.X(_0512_),
    .B(_0468_),
    .A(\u_pll.b_prev[3] ));
 sg13cmos5l_nand2_1 _2485_ (.Y(_0513_),
    .A(\u_pll.b_prev[3] ),
    .B(_0468_));
 sg13cmos5l_nand2_1 _2486_ (.Y(_0514_),
    .A(_0512_),
    .B(_0513_));
 sg13cmos5l_xnor2_1 _2487_ (.Y(_0515_),
    .A(_0511_),
    .B(_0514_));
 sg13cmos5l_nor2b_1 _2488_ (.A(_0515_),
    .B_N(_0510_),
    .Y(_0516_));
 sg13cmos5l_xnor2_1 _2489_ (.Y(_0517_),
    .A(_0510_),
    .B(_0515_));
 sg13cmos5l_xor2_1 _2490_ (.B(_0517_),
    .A(\phi[3] ),
    .X(_0518_));
 sg13cmos5l_a21oi_1 _2491_ (.A1(_0509_),
    .A2(_0518_),
    .Y(_0519_),
    .B1(_0504_));
 sg13cmos5l_nor2_1 _2492_ (.A(_0509_),
    .B(_0518_),
    .Y(_0520_));
 sg13cmos5l_a21oi_1 _2493_ (.A1(_0507_),
    .A2(_0519_),
    .Y(_0521_),
    .B1(_0520_));
 sg13cmos5l_a21o_1 _2494_ (.A2(_0519_),
    .A1(_0507_),
    .B1(_0520_),
    .X(_0522_));
 sg13cmos5l_and2_1 _2495_ (.A(\r_ndiv[4] ),
    .B(net154),
    .X(_0523_));
 sg13cmos5l_o21ai_1 _2496_ (.B1(_0513_),
    .Y(_0524_),
    .A1(_0494_),
    .A2(_0497_));
 sg13cmos5l_xnor2_1 _2497_ (.Y(_0525_),
    .A(\u_pll.b_now[4] ),
    .B(\u_pll.b_prev[4] ));
 sg13cmos5l_a21o_1 _2498_ (.A2(_0524_),
    .A1(_0512_),
    .B1(_0525_),
    .X(_0526_));
 sg13cmos5l_nand3_1 _2499_ (.B(_0524_),
    .C(_0525_),
    .A(_0512_),
    .Y(_0527_));
 sg13cmos5l_a21oi_1 _2500_ (.A1(_0526_),
    .A2(_0527_),
    .Y(_0528_),
    .B1(_0523_));
 sg13cmos5l_a21o_1 _2501_ (.A2(_0527_),
    .A1(_0526_),
    .B1(_0523_),
    .X(_0529_));
 sg13cmos5l_nand3_1 _2502_ (.B(_0526_),
    .C(_0527_),
    .A(_0523_),
    .Y(_0530_));
 sg13cmos5l_a21oi_1 _2503_ (.A1(_0529_),
    .A2(_0530_),
    .Y(_0531_),
    .B1(\phi[4] ));
 sg13cmos5l_and3_1 _2504_ (.X(_0532_),
    .A(\phi[4] ),
    .B(_0529_),
    .C(_0530_));
 sg13cmos5l_a21oi_1 _2505_ (.A1(\phi[3] ),
    .A2(_0517_),
    .Y(_0533_),
    .B1(_0516_));
 sg13cmos5l_nor3_1 _2506_ (.A(_0531_),
    .B(_0532_),
    .C(_0533_),
    .Y(_0534_));
 sg13cmos5l_or3_1 _2507_ (.A(_0531_),
    .B(_0532_),
    .C(_0533_),
    .X(_0535_));
 sg13cmos5l_o21ai_1 _2508_ (.B1(_0533_),
    .Y(_0536_),
    .A1(_0531_),
    .A2(_0532_));
 sg13cmos5l_nand2_1 _2509_ (.Y(_0537_),
    .A(_0535_),
    .B(_0536_));
 sg13cmos5l_xor2_1 _2510_ (.B(_0460_),
    .A(\phi[5] ),
    .X(_0538_));
 sg13cmos5l_a21oi_1 _2511_ (.A1(\phi[4] ),
    .A2(_0530_),
    .Y(_0539_),
    .B1(_0528_));
 sg13cmos5l_nor2b_1 _2512_ (.A(_0539_),
    .B_N(_0538_),
    .Y(_0540_));
 sg13cmos5l_nand2b_1 _2513_ (.Y(_0541_),
    .B(_0539_),
    .A_N(_0538_));
 sg13cmos5l_xnor2_1 _2514_ (.Y(_0542_),
    .A(_0538_),
    .B(_0539_));
 sg13cmos5l_and3_1 _2515_ (.X(_0543_),
    .A(_0535_),
    .B(_0536_),
    .C(_0542_));
 sg13cmos5l_nand3_1 _2516_ (.B(_0536_),
    .C(_0542_),
    .A(_0535_),
    .Y(_0544_));
 sg13cmos5l_or2_1 _2517_ (.X(_0545_),
    .B(_0540_),
    .A(_0534_));
 sg13cmos5l_o21ai_1 _2518_ (.B1(_0541_),
    .Y(_0546_),
    .A1(_0534_),
    .A2(_0540_));
 sg13cmos5l_o21ai_1 _2519_ (.B1(_0546_),
    .Y(_0547_),
    .A1(_0522_),
    .A2(_0544_));
 sg13cmos5l_a221oi_1 _2520_ (.B2(_0541_),
    .C1(_0462_),
    .B1(_0545_),
    .A1(_0521_),
    .Y(_0548_),
    .A2(_0543_));
 sg13cmos5l_nand2_1 _2521_ (.Y(_0549_),
    .A(_0458_),
    .B(_0464_));
 sg13cmos5l_o21ai_1 _2522_ (.B1(_0459_),
    .Y(_0550_),
    .A1(_0548_),
    .A2(_0549_));
 sg13cmos5l_nor2b_1 _2523_ (.A(\phi[8] ),
    .B_N(_0453_),
    .Y(_0551_));
 sg13cmos5l_xnor2_1 _2524_ (.Y(_0552_),
    .A(\phi[8] ),
    .B(_0453_));
 sg13cmos5l_xnor2_1 _2525_ (.Y(_0553_),
    .A(\phi[9] ),
    .B(\phi[8] ));
 sg13cmos5l_nand3_1 _2526_ (.B(_0552_),
    .C(_0553_),
    .A(_0550_),
    .Y(_0554_));
 sg13cmos5l_and2_1 _2527_ (.A(_0454_),
    .B(_0554_),
    .X(_0555_));
 sg13cmos5l_o21ai_1 _2528_ (.B1(_0449_),
    .Y(_0556_),
    .A1(_0450_),
    .A2(_0555_));
 sg13cmos5l_xnor2_1 _2529_ (.Y(_0557_),
    .A(\phi[11] ),
    .B(\phi[10] ));
 sg13cmos5l_xor2_1 _2530_ (.B(_0557_),
    .A(_0556_),
    .X(_0558_));
 sg13cmos5l_xnor2_1 _2531_ (.Y(_0559_),
    .A(_0556_),
    .B(_0557_));
 sg13cmos5l_a21oi_1 _2532_ (.A1(_0448_),
    .A2(_0559_),
    .Y(_0560_),
    .B1(net166));
 sg13cmos5l_nor2b_1 _2533_ (.A(_0560_),
    .B_N(_1196_),
    .Y(_0561_));
 sg13cmos5l_nand2b_1 _2534_ (.Y(_0562_),
    .B(_1196_),
    .A_N(_0560_));
 sg13cmos5l_a21oi_1 _2535_ (.A1(_0445_),
    .A2(_0561_),
    .Y(_0563_),
    .B1(\pll_coarse[5] ));
 sg13cmos5l_a21o_1 _2536_ (.A2(_0447_),
    .A1(\pll_coarse[4] ),
    .B1(\pll_coarse[5] ),
    .X(_0564_));
 sg13cmos5l_a21oi_1 _2537_ (.A1(_0448_),
    .A2(_0564_),
    .Y(_0565_),
    .B1(net166));
 sg13cmos5l_nand3b_1 _2538_ (.B(\u_pll.cbit[2] ),
    .C(\u_pll.cbit[0] ),
    .Y(_0566_),
    .A_N(net192));
 sg13cmos5l_nor3_1 _2539_ (.A(net189),
    .B(_0559_),
    .C(_0566_),
    .Y(_0567_));
 sg13cmos5l_or2_1 _2540_ (.X(_0568_),
    .B(_0567_),
    .A(_0565_));
 sg13cmos5l_a21oi_1 _2541_ (.A1(_0561_),
    .A2(_0568_),
    .Y(_0569_),
    .B1(_0563_));
 sg13cmos5l_o21ai_1 _2542_ (.B1(net171),
    .Y(_0570_),
    .A1(pll_start),
    .A2(_0569_));
 sg13cmos5l_inv_1 _2543_ (.Y(_0063_),
    .A(_0570_));
 sg13cmos5l_nand2_1 _2544_ (.Y(_0571_),
    .A(_1130_),
    .B(\u_pll.cbit[0] ));
 sg13cmos5l_o21ai_1 _2545_ (.B1(net166),
    .Y(_0572_),
    .A1(net192),
    .A2(_0571_));
 sg13cmos5l_a21oi_1 _2546_ (.A1(_0561_),
    .A2(_0572_),
    .Y(_0573_),
    .B1(\pll_coarse[0] ));
 sg13cmos5l_nor2_1 _2547_ (.A(net192),
    .B(\u_pll.cbit[0] ),
    .Y(_0574_));
 sg13cmos5l_nor3_1 _2548_ (.A(net192),
    .B(\u_pll.cbit[2] ),
    .C(\u_pll.cbit[0] ),
    .Y(_0575_));
 sg13cmos5l_and2_1 _2549_ (.A(net166),
    .B(_0575_),
    .X(_0576_));
 sg13cmos5l_inv_1 _2550_ (.Y(_0577_),
    .A(_0576_));
 sg13cmos5l_a22oi_1 _2551_ (.Y(_0578_),
    .B1(net110),
    .B2(_0576_),
    .A2(\pll_coarse[0] ),
    .A1(net189));
 sg13cmos5l_o21ai_1 _2552_ (.B1(net150),
    .Y(_0579_),
    .A1(_0562_),
    .A2(_0578_));
 sg13cmos5l_nor2_1 _2553_ (.A(_0573_),
    .B(_0579_),
    .Y(_0064_));
 sg13cmos5l_o21ai_1 _2554_ (.B1(net166),
    .Y(_0580_),
    .A1(\u_pll.cbit[2] ),
    .A2(_0444_));
 sg13cmos5l_a21oi_1 _2555_ (.A1(_0561_),
    .A2(_0580_),
    .Y(_0581_),
    .B1(\pll_coarse[1] ));
 sg13cmos5l_xnor2_1 _2556_ (.Y(_0582_),
    .A(\pll_coarse[1] ),
    .B(\pll_coarse[0] ));
 sg13cmos5l_nor3_1 _2557_ (.A(net189),
    .B(net192),
    .C(_0571_),
    .Y(_0583_));
 sg13cmos5l_a22oi_1 _2558_ (.Y(_0584_),
    .B1(_0583_),
    .B2(net111),
    .A2(_0582_),
    .A1(net189));
 sg13cmos5l_o21ai_1 _2559_ (.B1(net150),
    .Y(_0585_),
    .A1(_0562_),
    .A2(_0584_));
 sg13cmos5l_nor2_1 _2560_ (.A(_0581_),
    .B(_0585_),
    .Y(_0065_));
 sg13cmos5l_nand3_1 _2561_ (.B(_1130_),
    .C(\u_pll.cbit[0] ),
    .A(\u_pll.cbit[1] ),
    .Y(_0586_));
 sg13cmos5l_nand2_1 _2562_ (.Y(_0587_),
    .A(net166),
    .B(_0586_));
 sg13cmos5l_a21oi_1 _2563_ (.A1(_0561_),
    .A2(_0587_),
    .Y(_0588_),
    .B1(\pll_coarse[2] ));
 sg13cmos5l_a21o_1 _2564_ (.A2(\pll_coarse[0] ),
    .A1(\pll_coarse[1] ),
    .B1(\pll_coarse[2] ),
    .X(_0589_));
 sg13cmos5l_a21oi_1 _2565_ (.A1(_0446_),
    .A2(_0589_),
    .Y(_0590_),
    .B1(net166));
 sg13cmos5l_nor3_1 _2566_ (.A(net189),
    .B(\u_pll.cbit[2] ),
    .C(_0444_),
    .Y(_0591_));
 sg13cmos5l_a21oi_1 _2567_ (.A1(net111),
    .A2(_0591_),
    .Y(_0592_),
    .B1(_0590_));
 sg13cmos5l_o21ai_1 _2568_ (.B1(net150),
    .Y(_0593_),
    .A1(_0562_),
    .A2(_0592_));
 sg13cmos5l_nor2_1 _2569_ (.A(_0588_),
    .B(_0593_),
    .Y(_0066_));
 sg13cmos5l_nand2_1 _2570_ (.Y(_0594_),
    .A(\u_pll.cbit[2] ),
    .B(_0574_));
 sg13cmos5l_nand2_1 _2571_ (.Y(_0595_),
    .A(net167),
    .B(_0594_));
 sg13cmos5l_a21oi_1 _2572_ (.A1(_0561_),
    .A2(_0595_),
    .Y(_0596_),
    .B1(net450));
 sg13cmos5l_xnor2_1 _2573_ (.Y(_0597_),
    .A(_1131_),
    .B(_0446_));
 sg13cmos5l_nor2_1 _2574_ (.A(net190),
    .B(_0586_),
    .Y(_0598_));
 sg13cmos5l_a22oi_1 _2575_ (.Y(_0599_),
    .B1(_0598_),
    .B2(net111),
    .A2(_0597_),
    .A1(net190));
 sg13cmos5l_o21ai_1 _2576_ (.B1(net150),
    .Y(_0600_),
    .A1(_0562_),
    .A2(_0599_));
 sg13cmos5l_nor2_1 _2577_ (.A(_0596_),
    .B(_0600_),
    .Y(_0067_));
 sg13cmos5l_nand2_1 _2578_ (.Y(_0601_),
    .A(net167),
    .B(_0566_));
 sg13cmos5l_a21oi_1 _2579_ (.A1(_0561_),
    .A2(_0601_),
    .Y(_0602_),
    .B1(\pll_coarse[4] ));
 sg13cmos5l_xnor2_1 _2580_ (.Y(_0603_),
    .A(\pll_coarse[4] ),
    .B(_0447_));
 sg13cmos5l_nor2_1 _2581_ (.A(net190),
    .B(_0594_),
    .Y(_0604_));
 sg13cmos5l_a22oi_1 _2582_ (.Y(_0605_),
    .B1(_0604_),
    .B2(net111),
    .A2(_0603_),
    .A1(net190));
 sg13cmos5l_o21ai_1 _2583_ (.B1(net150),
    .Y(_0606_),
    .A1(_0562_),
    .A2(_0605_));
 sg13cmos5l_nor2_1 _2584_ (.A(_0602_),
    .B(_0606_),
    .Y(_0068_));
 sg13cmos5l_nor3_1 _2585_ (.A(net189),
    .B(_1146_),
    .C(_0575_),
    .Y(_0607_));
 sg13cmos5l_nor2_1 _2586_ (.A(\u_pll.st[2] ),
    .B(net183),
    .Y(_0608_));
 sg13cmos5l_nand2_1 _2587_ (.Y(_0609_),
    .A(_1146_),
    .B(_1147_));
 sg13cmos5l_or4_1 _2588_ (.A(_1189_),
    .B(_1193_),
    .C(_0607_),
    .D(_0608_),
    .X(_0610_));
 sg13cmos5l_inv_1 _2589_ (.Y(_0611_),
    .A(net116));
 sg13cmos5l_nand2_1 _2590_ (.Y(_0612_),
    .A(net443),
    .B(net116));
 sg13cmos5l_a21oi_1 _2591_ (.A1(_0550_),
    .A2(_0552_),
    .Y(_0613_),
    .B1(_0551_));
 sg13cmos5l_xnor2_1 _2592_ (.Y(_0614_),
    .A(_0553_),
    .B(_0613_));
 sg13cmos5l_inv_1 _2593_ (.Y(_0615_),
    .A(net113));
 sg13cmos5l_xnor2_1 _2594_ (.Y(_0616_),
    .A(_0451_),
    .B(_0555_));
 sg13cmos5l_nor2_1 _2595_ (.A(_1125_),
    .B(_0615_),
    .Y(_0617_));
 sg13cmos5l_nand2_1 _2596_ (.Y(_0618_),
    .A(_1125_),
    .B(_0615_));
 sg13cmos5l_xnor2_1 _2597_ (.Y(_0619_),
    .A(_0550_),
    .B(_0552_));
 sg13cmos5l_nor2_1 _2598_ (.A(_1126_),
    .B(_0619_),
    .Y(_0620_));
 sg13cmos5l_inv_1 _2599_ (.Y(_0621_),
    .A(_0620_));
 sg13cmos5l_o21ai_1 _2600_ (.B1(_0535_),
    .Y(_0622_),
    .A1(_0522_),
    .A2(_0537_));
 sg13cmos5l_xor2_1 _2601_ (.B(_0622_),
    .A(_0542_),
    .X(_0623_));
 sg13cmos5l_or2_1 _2602_ (.X(_0624_),
    .B(_0623_),
    .A(\u_pll.integ[5] ));
 sg13cmos5l_and2_1 _2603_ (.A(\u_pll.integ[5] ),
    .B(_0623_),
    .X(_0625_));
 sg13cmos5l_xnor2_1 _2604_ (.Y(_0626_),
    .A(_0521_),
    .B(_0537_));
 sg13cmos5l_nand2_1 _2605_ (.Y(_0627_),
    .A(\u_pll.integ[4] ),
    .B(_0626_));
 sg13cmos5l_xnor2_1 _2606_ (.Y(_0628_),
    .A(\u_pll.integ[4] ),
    .B(_0626_));
 sg13cmos5l_xnor2_1 _2607_ (.Y(_0629_),
    .A(_0509_),
    .B(_0518_));
 sg13cmos5l_and3_1 _2608_ (.X(_0630_),
    .A(_0505_),
    .B(_0507_),
    .C(_0629_));
 sg13cmos5l_a21oi_1 _2609_ (.A1(_0505_),
    .A2(_0507_),
    .Y(_0631_),
    .B1(_0629_));
 sg13cmos5l_nor2_1 _2610_ (.A(_0630_),
    .B(_0631_),
    .Y(_0632_));
 sg13cmos5l_nor3_1 _2611_ (.A(_1128_),
    .B(_0630_),
    .C(_0631_),
    .Y(_0633_));
 sg13cmos5l_o21ai_1 _2612_ (.B1(_1128_),
    .Y(_0634_),
    .A1(_0630_),
    .A2(_0631_));
 sg13cmos5l_nand2b_1 _2613_ (.Y(_0635_),
    .B(_0634_),
    .A_N(_0633_));
 sg13cmos5l_nand3_1 _2614_ (.B(_0492_),
    .C(_0506_),
    .A(_0482_),
    .Y(_0636_));
 sg13cmos5l_nand2_1 _2615_ (.Y(_0637_),
    .A(_0507_),
    .B(_0636_));
 sg13cmos5l_inv_1 _2616_ (.Y(_0638_),
    .A(_0637_));
 sg13cmos5l_nand3_1 _2617_ (.B(_0507_),
    .C(_0636_),
    .A(\u_pll.integ[2] ),
    .Y(_0639_));
 sg13cmos5l_a21oi_1 _2618_ (.A1(_0507_),
    .A2(_0636_),
    .Y(_0640_),
    .B1(\u_pll.integ[2] ));
 sg13cmos5l_xor2_1 _2619_ (.B(_0637_),
    .A(\u_pll.integ[2] ),
    .X(_0641_));
 sg13cmos5l_nor2_1 _2620_ (.A(_1129_),
    .B(_0491_),
    .Y(_0642_));
 sg13cmos5l_nand2_1 _2621_ (.Y(_0643_),
    .A(_1129_),
    .B(_0491_));
 sg13cmos5l_nand2b_1 _2622_ (.Y(_0644_),
    .B(_0643_),
    .A_N(_0642_));
 sg13cmos5l_nand2_1 _2623_ (.Y(_0645_),
    .A(\u_pll.integ[0] ),
    .B(_0487_));
 sg13cmos5l_inv_1 _2624_ (.Y(_0646_),
    .A(_0645_));
 sg13cmos5l_a21oi_1 _2625_ (.A1(_0643_),
    .A2(_0646_),
    .Y(_0647_),
    .B1(_0642_));
 sg13cmos5l_o21ai_1 _2626_ (.B1(_0639_),
    .Y(_0648_),
    .A1(_0640_),
    .A2(_0647_));
 sg13cmos5l_a21oi_1 _2627_ (.A1(_0634_),
    .A2(_0648_),
    .Y(_0649_),
    .B1(_0633_));
 sg13cmos5l_o21ai_1 _2628_ (.B1(_0627_),
    .Y(_0650_),
    .A1(_0628_),
    .A2(_0649_));
 sg13cmos5l_a21o_1 _2629_ (.A2(_0650_),
    .A1(_0624_),
    .B1(_0625_),
    .X(_0651_));
 sg13cmos5l_nor2_1 _2630_ (.A(_0462_),
    .B(_0463_),
    .Y(_0652_));
 sg13cmos5l_xnor2_1 _2631_ (.Y(_0653_),
    .A(_0547_),
    .B(_0652_));
 sg13cmos5l_inv_1 _2632_ (.Y(_0654_),
    .A(_0653_));
 sg13cmos5l_nor2_1 _2633_ (.A(_1127_),
    .B(_0653_),
    .Y(_0655_));
 sg13cmos5l_and2_1 _2634_ (.A(_1127_),
    .B(_0653_),
    .X(_0656_));
 sg13cmos5l_nor2_1 _2635_ (.A(_0655_),
    .B(_0656_),
    .Y(_0657_));
 sg13cmos5l_nand2_1 _2636_ (.Y(_0658_),
    .A(_0458_),
    .B(_0459_));
 sg13cmos5l_o21ai_1 _2637_ (.B1(_0658_),
    .Y(_0659_),
    .A1(_0463_),
    .A2(_0548_));
 sg13cmos5l_or3_1 _2638_ (.A(_0463_),
    .B(_0548_),
    .C(_0658_),
    .X(_0660_));
 sg13cmos5l_nand2_1 _2639_ (.Y(_0661_),
    .A(_0659_),
    .B(_0660_));
 sg13cmos5l_inv_1 _2640_ (.Y(_0662_),
    .A(_0661_));
 sg13cmos5l_a21oi_1 _2641_ (.A1(_0659_),
    .A2(_0660_),
    .Y(_0663_),
    .B1(\u_pll.integ[7] ));
 sg13cmos5l_nand2b_1 _2642_ (.Y(_0664_),
    .B(_0661_),
    .A_N(\u_pll.integ[7] ));
 sg13cmos5l_and3_1 _2643_ (.X(_0665_),
    .A(\u_pll.integ[7] ),
    .B(_0659_),
    .C(_0660_));
 sg13cmos5l_nor2_1 _2644_ (.A(_0663_),
    .B(_0665_),
    .Y(_0666_));
 sg13cmos5l_nor4_1 _2645_ (.A(_0655_),
    .B(_0656_),
    .C(_0663_),
    .D(_0665_),
    .Y(_0667_));
 sg13cmos5l_a221oi_1 _2646_ (.B2(_0651_),
    .C1(_0665_),
    .B1(_0667_),
    .A1(_0655_),
    .Y(_0668_),
    .A2(_0664_));
 sg13cmos5l_xnor2_1 _2647_ (.Y(_0669_),
    .A(_1126_),
    .B(_0619_));
 sg13cmos5l_o21ai_1 _2648_ (.B1(_0621_),
    .Y(_0670_),
    .A1(_0668_),
    .A2(_0669_));
 sg13cmos5l_a21oi_1 _2649_ (.A1(_0618_),
    .A2(_0670_),
    .Y(_0671_),
    .B1(_0617_));
 sg13cmos5l_nand2_1 _2650_ (.Y(_0672_),
    .A(\u_pll.integ[10] ),
    .B(net112));
 sg13cmos5l_a22oi_1 _2651_ (.Y(_0673_),
    .B1(net112),
    .B2(\u_pll.integ[10] ),
    .A2(net110),
    .A1(\u_pll.integ[11] ));
 sg13cmos5l_or2_1 _2652_ (.X(_0674_),
    .B(net112),
    .A(\u_pll.integ[10] ));
 sg13cmos5l_a21oi_1 _2653_ (.A1(\u_pll.integ[11] ),
    .A2(net110),
    .Y(_0675_),
    .B1(_0674_));
 sg13cmos5l_a221oi_1 _2654_ (.B2(_0673_),
    .C1(_0675_),
    .B1(_0671_),
    .A1(_1123_),
    .Y(_0676_),
    .A2(_0559_));
 sg13cmos5l_xnor2_1 _2655_ (.Y(_0677_),
    .A(\u_pll.integ[12] ),
    .B(net110));
 sg13cmos5l_xnor2_1 _2656_ (.Y(_0678_),
    .A(_0676_),
    .B(_0677_));
 sg13cmos5l_xor2_1 _2657_ (.B(_0677_),
    .A(_0676_),
    .X(_0679_));
 sg13cmos5l_nand2b_1 _2658_ (.Y(_0680_),
    .B(_0678_),
    .A_N(net112));
 sg13cmos5l_nor2_1 _2659_ (.A(net113),
    .B(_0679_),
    .Y(_0681_));
 sg13cmos5l_o21ai_1 _2660_ (.B1(_0559_),
    .Y(_0682_),
    .A1(net113),
    .A2(_0680_));
 sg13cmos5l_nand2_1 _2661_ (.Y(_0683_),
    .A(_0619_),
    .B(_0661_));
 sg13cmos5l_and2_1 _2662_ (.A(_0681_),
    .B(_0683_),
    .X(_0684_));
 sg13cmos5l_xnor2_1 _2663_ (.Y(_0685_),
    .A(\u_pll.integ[11] ),
    .B(net110));
 sg13cmos5l_nand2_1 _2664_ (.Y(_0686_),
    .A(_0672_),
    .B(_0674_));
 sg13cmos5l_o21ai_1 _2665_ (.B1(_0672_),
    .Y(_0687_),
    .A1(_0671_),
    .A2(_0686_));
 sg13cmos5l_xnor2_1 _2666_ (.Y(_0688_),
    .A(_0685_),
    .B(_0687_));
 sg13cmos5l_nor2_1 _2667_ (.A(_0626_),
    .B(_0688_),
    .Y(_0689_));
 sg13cmos5l_nor2_1 _2668_ (.A(_0623_),
    .B(_0679_),
    .Y(_0690_));
 sg13cmos5l_xnor2_1 _2669_ (.Y(_0691_),
    .A(_0623_),
    .B(_0678_));
 sg13cmos5l_nand2_1 _2670_ (.Y(_0692_),
    .A(_0689_),
    .B(_0691_));
 sg13cmos5l_nor2_1 _2671_ (.A(_0689_),
    .B(_0691_),
    .Y(_0693_));
 sg13cmos5l_xnor2_1 _2672_ (.Y(_0694_),
    .A(_0689_),
    .B(_0691_));
 sg13cmos5l_xnor2_1 _2673_ (.Y(_0695_),
    .A(_1125_),
    .B(net113));
 sg13cmos5l_xnor2_1 _2674_ (.Y(_0696_),
    .A(_0670_),
    .B(_0695_));
 sg13cmos5l_nor2_1 _2675_ (.A(_0637_),
    .B(_0696_),
    .Y(_0697_));
 sg13cmos5l_inv_1 _2676_ (.Y(_0698_),
    .A(_0697_));
 sg13cmos5l_xnor2_1 _2677_ (.Y(_0699_),
    .A(_0671_),
    .B(_0686_));
 sg13cmos5l_nand2b_1 _2678_ (.Y(_0700_),
    .B(_0632_),
    .A_N(_0699_));
 sg13cmos5l_xor2_1 _2679_ (.B(_0699_),
    .A(_0632_),
    .X(_0701_));
 sg13cmos5l_or2_1 _2680_ (.X(_0702_),
    .B(_0701_),
    .A(_0698_));
 sg13cmos5l_xor2_1 _2681_ (.B(_0669_),
    .A(_0668_),
    .X(_0703_));
 sg13cmos5l_nand2b_1 _2682_ (.Y(_0704_),
    .B(_0703_),
    .A_N(_0491_));
 sg13cmos5l_xnor2_1 _2683_ (.Y(_0705_),
    .A(_0638_),
    .B(_0696_));
 sg13cmos5l_nor2b_1 _2684_ (.A(_0704_),
    .B_N(_0705_),
    .Y(_0706_));
 sg13cmos5l_xnor2_1 _2685_ (.Y(_0707_),
    .A(_0491_),
    .B(_0703_));
 sg13cmos5l_a21oi_1 _2686_ (.A1(_0651_),
    .A2(_0657_),
    .Y(_0708_),
    .B1(_0655_));
 sg13cmos5l_xnor2_1 _2687_ (.Y(_0709_),
    .A(_0666_),
    .B(_0708_));
 sg13cmos5l_and2_1 _2688_ (.A(_0487_),
    .B(_0709_),
    .X(_0710_));
 sg13cmos5l_and2_1 _2689_ (.A(_0707_),
    .B(_0710_),
    .X(_0711_));
 sg13cmos5l_xnor2_1 _2690_ (.Y(_0712_),
    .A(_0704_),
    .B(_0705_));
 sg13cmos5l_a21oi_1 _2691_ (.A1(_0711_),
    .A2(_0712_),
    .Y(_0713_),
    .B1(_0706_));
 sg13cmos5l_xnor2_1 _2692_ (.Y(_0714_),
    .A(_0698_),
    .B(_0701_));
 sg13cmos5l_o21ai_1 _2693_ (.B1(_0702_),
    .Y(_0715_),
    .A1(_0713_),
    .A2(_0714_));
 sg13cmos5l_xor2_1 _2694_ (.B(_0688_),
    .A(_0626_),
    .X(_0716_));
 sg13cmos5l_nor2_1 _2695_ (.A(_0700_),
    .B(_0716_),
    .Y(_0717_));
 sg13cmos5l_xor2_1 _2696_ (.B(_0716_),
    .A(_0700_),
    .X(_0718_));
 sg13cmos5l_nand3b_1 _2697_ (.B(_0715_),
    .C(_0718_),
    .Y(_0719_),
    .A_N(_0694_));
 sg13cmos5l_nor2_1 _2698_ (.A(_0662_),
    .B(_0679_),
    .Y(_0720_));
 sg13cmos5l_nand2_1 _2699_ (.Y(_0721_),
    .A(_0661_),
    .B(_0678_));
 sg13cmos5l_nand2b_1 _2700_ (.Y(_0722_),
    .B(_0653_),
    .A_N(_0623_));
 sg13cmos5l_a21oi_1 _2701_ (.A1(_0692_),
    .A2(_0717_),
    .Y(_0723_),
    .B1(_0693_));
 sg13cmos5l_a221oi_1 _2702_ (.B2(_0722_),
    .C1(_0693_),
    .B1(_0720_),
    .A1(_0692_),
    .Y(_0724_),
    .A2(_0717_));
 sg13cmos5l_nor2_1 _2703_ (.A(_0653_),
    .B(_0690_),
    .Y(_0725_));
 sg13cmos5l_nand2_1 _2704_ (.Y(_0726_),
    .A(_0662_),
    .B(_0725_));
 sg13cmos5l_a22oi_1 _2705_ (.Y(_0727_),
    .B1(_0726_),
    .B2(_0721_),
    .A2(_0724_),
    .A1(_0719_));
 sg13cmos5l_a21oi_1 _2706_ (.A1(_0619_),
    .A2(_0720_),
    .Y(_0728_),
    .B1(net113));
 sg13cmos5l_nand2b_1 _2707_ (.Y(_0729_),
    .B(_0721_),
    .A_N(_0619_));
 sg13cmos5l_a21o_1 _2708_ (.A2(_0729_),
    .A1(net113),
    .B1(_0728_),
    .X(_0730_));
 sg13cmos5l_a221oi_1 _2709_ (.B2(_0721_),
    .C1(_0730_),
    .B1(_0726_),
    .A1(_0719_),
    .Y(_0731_),
    .A2(_0724_));
 sg13cmos5l_xor2_1 _2710_ (.B(_0681_),
    .A(net112),
    .X(_0732_));
 sg13cmos5l_o21ai_1 _2711_ (.B1(_0732_),
    .Y(_0733_),
    .A1(_0684_),
    .A2(_0731_));
 sg13cmos5l_xnor2_1 _2712_ (.Y(_0734_),
    .A(_0559_),
    .B(net112));
 sg13cmos5l_nand2_1 _2713_ (.Y(_0735_),
    .A(_0678_),
    .B(_0734_));
 sg13cmos5l_o21ai_1 _2714_ (.B1(_0735_),
    .Y(_0736_),
    .A1(net110),
    .A2(_0678_));
 sg13cmos5l_o21ai_1 _2715_ (.B1(_0682_),
    .Y(_0737_),
    .A1(_0733_),
    .A2(_0736_));
 sg13cmos5l_inv_1 _2716_ (.Y(_0738_),
    .A(_0737_));
 sg13cmos5l_o21ai_1 _2717_ (.B1(_0733_),
    .Y(_0739_),
    .A1(_0615_),
    .A2(_0680_));
 sg13cmos5l_xnor2_1 _2718_ (.Y(_0740_),
    .A(_0736_),
    .B(_0739_));
 sg13cmos5l_or3_1 _2719_ (.A(_0684_),
    .B(_0731_),
    .C(_0732_),
    .X(_0741_));
 sg13cmos5l_nand2_1 _2720_ (.Y(_0742_),
    .A(_0733_),
    .B(_0741_));
 sg13cmos5l_nor2_1 _2721_ (.A(_0679_),
    .B(_0722_),
    .Y(_0743_));
 sg13cmos5l_nand2_1 _2722_ (.Y(_0744_),
    .A(_0719_),
    .B(_0723_));
 sg13cmos5l_a21oi_1 _2723_ (.A1(_0719_),
    .A2(_0723_),
    .Y(_0745_),
    .B1(_0743_));
 sg13cmos5l_o21ai_1 _2724_ (.B1(_0726_),
    .Y(_0746_),
    .A1(_0662_),
    .A2(_0745_));
 sg13cmos5l_nand2_1 _2725_ (.Y(_0747_),
    .A(_0728_),
    .B(_0729_));
 sg13cmos5l_mux2_1 _2726_ (.A0(_0747_),
    .A1(_0730_),
    .S(_0727_),
    .X(_0748_));
 sg13cmos5l_nor2_1 _2727_ (.A(_0725_),
    .B(_0743_),
    .Y(_0749_));
 sg13cmos5l_a21oi_1 _2728_ (.A1(_0715_),
    .A2(_0718_),
    .Y(_0750_),
    .B1(_0717_));
 sg13cmos5l_xnor2_1 _2729_ (.Y(_0751_),
    .A(_0694_),
    .B(_0750_));
 sg13cmos5l_o21ai_1 _2730_ (.B1(_0751_),
    .Y(_0752_),
    .A1(_0744_),
    .A2(_0749_));
 sg13cmos5l_nor2_1 _2731_ (.A(_0748_),
    .B(_0752_),
    .Y(_0753_));
 sg13cmos5l_and4_1 _2732_ (.A(_0737_),
    .B(_0742_),
    .C(_0746_),
    .D(_0753_),
    .X(_0754_));
 sg13cmos5l_nor2b_1 _2733_ (.A(_0740_),
    .B_N(_0754_),
    .Y(_0755_));
 sg13cmos5l_xnor2_1 _2734_ (.Y(_0756_),
    .A(_0635_),
    .B(_0648_));
 sg13cmos5l_inv_1 _2735_ (.Y(_0757_),
    .A(_0756_));
 sg13cmos5l_a21oi_1 _2736_ (.A1(net105),
    .A2(_0757_),
    .Y(_0758_),
    .B1(_0738_));
 sg13cmos5l_nor3_1 _2737_ (.A(_1172_),
    .B(_1189_),
    .C(_0607_),
    .Y(_0759_));
 sg13cmos5l_inv_1 _2738_ (.Y(_0760_),
    .A(_0759_));
 sg13cmos5l_or2_1 _2739_ (.X(_0761_),
    .B(_0688_),
    .A(_0679_));
 sg13cmos5l_nand2_1 _2740_ (.Y(_0762_),
    .A(_0756_),
    .B(_0761_));
 sg13cmos5l_nand2_1 _2741_ (.Y(_0763_),
    .A(_0679_),
    .B(_0688_));
 sg13cmos5l_a21oi_1 _2742_ (.A1(_0679_),
    .A2(_0688_),
    .Y(_0764_),
    .B1(_1178_));
 sg13cmos5l_a21oi_1 _2743_ (.A1(_0762_),
    .A2(_0764_),
    .Y(_0765_),
    .B1(_0760_));
 sg13cmos5l_o21ai_1 _2744_ (.B1(_0765_),
    .Y(_0766_),
    .A1(_1179_),
    .A2(_0758_));
 sg13cmos5l_a21oi_1 _2745_ (.A1(_0612_),
    .A2(_0766_),
    .Y(_0069_),
    .B1(net155));
 sg13cmos5l_nand2_1 _2746_ (.Y(_0767_),
    .A(net449),
    .B(net116));
 sg13cmos5l_xor2_1 _2747_ (.B(_0649_),
    .A(_0628_),
    .X(_0768_));
 sg13cmos5l_inv_1 _2748_ (.Y(_0769_),
    .A(_0768_));
 sg13cmos5l_a21oi_1 _2749_ (.A1(net105),
    .A2(_0769_),
    .Y(_0770_),
    .B1(_0738_));
 sg13cmos5l_nand2_1 _2750_ (.Y(_0771_),
    .A(_0761_),
    .B(_0768_));
 sg13cmos5l_a21oi_1 _2751_ (.A1(_0764_),
    .A2(_0771_),
    .Y(_0772_),
    .B1(_0760_));
 sg13cmos5l_o21ai_1 _2752_ (.B1(_0772_),
    .Y(_0773_),
    .A1(_1179_),
    .A2(_0770_));
 sg13cmos5l_a21oi_1 _2753_ (.A1(_0767_),
    .A2(_0773_),
    .Y(_0070_),
    .B1(net155));
 sg13cmos5l_nand2_1 _2754_ (.Y(_0774_),
    .A(\pll_fine[2] ),
    .B(net116));
 sg13cmos5l_xor2_1 _2755_ (.B(_0623_),
    .A(\u_pll.integ[5] ),
    .X(_0775_));
 sg13cmos5l_xor2_1 _2756_ (.B(_0775_),
    .A(_0650_),
    .X(_0776_));
 sg13cmos5l_xnor2_1 _2757_ (.Y(_0777_),
    .A(_0650_),
    .B(_0775_));
 sg13cmos5l_a21oi_1 _2758_ (.A1(net105),
    .A2(_0777_),
    .Y(_0778_),
    .B1(_0738_));
 sg13cmos5l_nand2_1 _2759_ (.Y(_0779_),
    .A(_0761_),
    .B(_0776_));
 sg13cmos5l_a21oi_1 _2760_ (.A1(_0764_),
    .A2(_0779_),
    .Y(_0780_),
    .B1(_0760_));
 sg13cmos5l_o21ai_1 _2761_ (.B1(_0780_),
    .Y(_0781_),
    .A1(_1179_),
    .A2(_0778_));
 sg13cmos5l_a21oi_1 _2762_ (.A1(_0774_),
    .A2(_0781_),
    .Y(_0071_),
    .B1(net155));
 sg13cmos5l_nand2_1 _2763_ (.Y(_0782_),
    .A(\pll_fine[3] ),
    .B(net116));
 sg13cmos5l_xnor2_1 _2764_ (.Y(_0783_),
    .A(_0651_),
    .B(_0657_));
 sg13cmos5l_a21oi_1 _2765_ (.A1(net105),
    .A2(_0783_),
    .Y(_0784_),
    .B1(_0738_));
 sg13cmos5l_nand2b_1 _2766_ (.Y(_0785_),
    .B(_0761_),
    .A_N(_0783_));
 sg13cmos5l_a21oi_1 _2767_ (.A1(_0764_),
    .A2(_0785_),
    .Y(_0786_),
    .B1(_0760_));
 sg13cmos5l_o21ai_1 _2768_ (.B1(_0786_),
    .Y(_0787_),
    .A1(_1179_),
    .A2(_0784_));
 sg13cmos5l_a21oi_1 _2769_ (.A1(_0782_),
    .A2(_0787_),
    .Y(_0072_),
    .B1(net155));
 sg13cmos5l_nand2_1 _2770_ (.Y(_0788_),
    .A(\pll_fine[4] ),
    .B(net116));
 sg13cmos5l_xnor2_1 _2771_ (.Y(_0789_),
    .A(_0487_),
    .B(_0709_));
 sg13cmos5l_a21oi_1 _2772_ (.A1(net105),
    .A2(_0789_),
    .Y(_0790_),
    .B1(_0738_));
 sg13cmos5l_nand2_1 _2773_ (.Y(_0791_),
    .A(_0709_),
    .B(_0761_));
 sg13cmos5l_a21oi_1 _2774_ (.A1(_0764_),
    .A2(_0791_),
    .Y(_0792_),
    .B1(_0760_));
 sg13cmos5l_o21ai_1 _2775_ (.B1(_0792_),
    .Y(_0793_),
    .A1(_1179_),
    .A2(_0790_));
 sg13cmos5l_a21oi_1 _2776_ (.A1(_0788_),
    .A2(_0793_),
    .Y(_0073_),
    .B1(net155));
 sg13cmos5l_nand2_1 _2777_ (.Y(_0794_),
    .A(_1178_),
    .B(_0737_));
 sg13cmos5l_xnor2_1 _2778_ (.Y(_0795_),
    .A(_0707_),
    .B(_0710_));
 sg13cmos5l_a21oi_1 _2779_ (.A1(net105),
    .A2(_0795_),
    .Y(_0796_),
    .B1(_0794_));
 sg13cmos5l_and2_1 _2780_ (.A(_0761_),
    .B(_0763_),
    .X(_0797_));
 sg13cmos5l_nor2b_1 _2781_ (.A(_0703_),
    .B_N(_0797_),
    .Y(_0798_));
 sg13cmos5l_nand2_1 _2782_ (.Y(_0799_),
    .A(_1181_),
    .B(_0761_));
 sg13cmos5l_nor2_1 _2783_ (.A(_0798_),
    .B(_0799_),
    .Y(_0800_));
 sg13cmos5l_o21ai_1 _2784_ (.B1(net182),
    .Y(_0801_),
    .A1(_0796_),
    .A2(_0800_));
 sg13cmos5l_a21oi_1 _2785_ (.A1(net167),
    .A2(_1147_),
    .Y(_0802_),
    .B1(net116));
 sg13cmos5l_o21ai_1 _2786_ (.B1(net151),
    .Y(_0803_),
    .A1(\pll_fine[5] ),
    .A2(_0611_));
 sg13cmos5l_a21oi_1 _2787_ (.A1(_0801_),
    .A2(_0802_),
    .Y(_0074_),
    .B1(_0803_));
 sg13cmos5l_xnor2_1 _2788_ (.Y(_0804_),
    .A(_0711_),
    .B(_0712_));
 sg13cmos5l_a21oi_1 _2789_ (.A1(net105),
    .A2(_0804_),
    .Y(_0805_),
    .B1(_0794_));
 sg13cmos5l_a21oi_1 _2790_ (.A1(_0696_),
    .A2(_0797_),
    .Y(_0806_),
    .B1(_0799_));
 sg13cmos5l_o21ai_1 _2791_ (.B1(net182),
    .Y(_0807_),
    .A1(_0805_),
    .A2(_0806_));
 sg13cmos5l_o21ai_1 _2792_ (.B1(net151),
    .Y(_0808_),
    .A1(\pll_fine[6] ),
    .A2(_0611_));
 sg13cmos5l_a21oi_1 _2793_ (.A1(_0802_),
    .A2(_0807_),
    .Y(_0075_),
    .B1(_0808_));
 sg13cmos5l_xnor2_1 _2794_ (.Y(_0809_),
    .A(_0713_),
    .B(_0714_));
 sg13cmos5l_a21oi_1 _2795_ (.A1(_0755_),
    .A2(_0809_),
    .Y(_0810_),
    .B1(_0794_));
 sg13cmos5l_a21oi_1 _2796_ (.A1(_0699_),
    .A2(_0797_),
    .Y(_0811_),
    .B1(_0799_));
 sg13cmos5l_o21ai_1 _2797_ (.B1(net181),
    .Y(_0812_),
    .A1(_0810_),
    .A2(_0811_));
 sg13cmos5l_o21ai_1 _2798_ (.B1(net151),
    .Y(_0813_),
    .A1(\pll_fine[7] ),
    .A2(_0611_));
 sg13cmos5l_a21oi_1 _2799_ (.A1(_0802_),
    .A2(_0812_),
    .Y(_0076_),
    .B1(_0813_));
 sg13cmos5l_o21ai_1 _2800_ (.B1(net184),
    .Y(_0814_),
    .A1(_1178_),
    .A2(_0678_));
 sg13cmos5l_inv_1 _2801_ (.Y(_0815_),
    .A(_0814_));
 sg13cmos5l_xnor2_1 _2802_ (.Y(_0816_),
    .A(_0715_),
    .B(_0718_));
 sg13cmos5l_a21o_1 _2803_ (.A2(_0816_),
    .A1(net105),
    .B1(_0794_),
    .X(_0817_));
 sg13cmos5l_a21oi_1 _2804_ (.A1(_0815_),
    .A2(_0817_),
    .Y(_0818_),
    .B1(net116));
 sg13cmos5l_a21oi_1 _2805_ (.A1(\pll_fine[8] ),
    .A2(_0610_),
    .Y(_0819_),
    .B1(net156));
 sg13cmos5l_nand2b_1 _2806_ (.Y(_0077_),
    .B(_0819_),
    .A_N(_0818_));
 sg13cmos5l_nor2b_1 _2807_ (.A(_0637_),
    .B_N(_0492_),
    .Y(_0820_));
 sg13cmos5l_or4_1 _2808_ (.A(_0626_),
    .B(_0632_),
    .C(_0722_),
    .D(_0820_),
    .X(_0821_));
 sg13cmos5l_nor4_1 _2809_ (.A(net113),
    .B(net112),
    .C(_0683_),
    .D(_0821_),
    .Y(_0822_));
 sg13cmos5l_nand4_1 _2810_ (.B(_0626_),
    .C(_0632_),
    .A(_0623_),
    .Y(_0823_),
    .D(_0638_));
 sg13cmos5l_nor4_1 _2811_ (.A(_0619_),
    .B(_0653_),
    .C(_0661_),
    .D(_0823_),
    .Y(_0824_));
 sg13cmos5l_and4_1 _2812_ (.A(net110),
    .B(net113),
    .C(net112),
    .D(_0824_),
    .X(_0825_));
 sg13cmos5l_a21oi_1 _2813_ (.A1(_0559_),
    .A2(_0822_),
    .Y(_0826_),
    .B1(_0825_));
 sg13cmos5l_nor4_1 _2814_ (.A(\u_pll.ovf ),
    .B(_1180_),
    .C(_0734_),
    .D(_0826_),
    .Y(_0827_));
 sg13cmos5l_a22oi_1 _2815_ (.Y(_0828_),
    .B1(_0797_),
    .B2(_0827_),
    .A2(_1180_),
    .A1(lock_ok));
 sg13cmos5l_nor2_1 _2816_ (.A(net157),
    .B(_0828_),
    .Y(_0078_));
 sg13cmos5l_nor2_1 _2817_ (.A(\u_pll.ticks[5] ),
    .B(\u_pll.ticks[7] ),
    .Y(_0829_));
 sg13cmos5l_nor2_1 _2818_ (.A(\u_pll.ticks[3] ),
    .B(\u_pll.ticks[4] ),
    .Y(_0830_));
 sg13cmos5l_nand4_1 _2819_ (.B(_1183_),
    .C(_0829_),
    .A(_1182_),
    .Y(_0831_),
    .D(_0830_));
 sg13cmos5l_nand2_1 _2820_ (.Y(_0832_),
    .A(\ctrl[6] ),
    .B(_0831_));
 sg13cmos5l_nor2_1 _2821_ (.A(hold),
    .B(_0608_),
    .Y(_0833_));
 sg13cmos5l_nor2_1 _2822_ (.A(_0832_),
    .B(_0833_),
    .Y(_0834_));
 sg13cmos5l_nand3_1 _2823_ (.B(\u_pll.ticks[7] ),
    .C(\u_pll.ticks[6] ),
    .A(\u_pll.ticks[5] ),
    .Y(_0835_));
 sg13cmos5l_nor4_1 _2824_ (.A(_1143_),
    .B(_1177_),
    .C(_1182_),
    .D(_0835_),
    .Y(_0836_));
 sg13cmos5l_inv_1 _2825_ (.Y(_0837_),
    .A(_0836_));
 sg13cmos5l_nor3_1 _2826_ (.A(_0832_),
    .B(_0833_),
    .C(_0837_),
    .Y(_0838_));
 sg13cmos5l_nand2_1 _2827_ (.Y(_0839_),
    .A(net130),
    .B(_0836_));
 sg13cmos5l_a21oi_1 _2828_ (.A1(_1117_),
    .A2(hold),
    .Y(_0840_),
    .B1(net183));
 sg13cmos5l_a22oi_1 _2829_ (.Y(_0841_),
    .B1(net130),
    .B2(_0837_),
    .A2(_0831_),
    .A1(_1189_));
 sg13cmos5l_nand2_1 _2830_ (.Y(_0842_),
    .A(_0840_),
    .B(_0841_));
 sg13cmos5l_a22oi_1 _2831_ (.Y(_0843_),
    .B1(net114),
    .B2(_0487_),
    .A2(net128),
    .A1(\phi[0] ));
 sg13cmos5l_nor2_1 _2832_ (.A(net157),
    .B(_0843_),
    .Y(_0079_));
 sg13cmos5l_nand3_1 _2833_ (.B(net130),
    .C(_0836_),
    .A(\phi[1] ),
    .Y(_0844_));
 sg13cmos5l_a21oi_1 _2834_ (.A1(\phi[1] ),
    .A2(net130),
    .Y(_0845_),
    .B1(net114));
 sg13cmos5l_a21oi_1 _2835_ (.A1(_0491_),
    .A2(_0844_),
    .Y(_0846_),
    .B1(_0845_));
 sg13cmos5l_and2_1 _2836_ (.A(net151),
    .B(_0846_),
    .X(_0080_));
 sg13cmos5l_a21oi_1 _2837_ (.A1(\phi[2] ),
    .A2(net127),
    .Y(_0847_),
    .B1(_0638_));
 sg13cmos5l_a21oi_1 _2838_ (.A1(\phi[2] ),
    .A2(net129),
    .Y(_0848_),
    .B1(net114));
 sg13cmos5l_nor3_1 _2839_ (.A(net156),
    .B(_0847_),
    .C(_0848_),
    .Y(_0081_));
 sg13cmos5l_a21oi_1 _2840_ (.A1(\phi[3] ),
    .A2(net128),
    .Y(_0849_),
    .B1(_0632_));
 sg13cmos5l_a21oi_1 _2841_ (.A1(\phi[3] ),
    .A2(net130),
    .Y(_0850_),
    .B1(net115));
 sg13cmos5l_nor3_1 _2842_ (.A(net157),
    .B(_0849_),
    .C(_0850_),
    .Y(_0082_));
 sg13cmos5l_a21oi_1 _2843_ (.A1(\phi[4] ),
    .A2(net128),
    .Y(_0851_),
    .B1(_0626_));
 sg13cmos5l_a21oi_1 _2844_ (.A1(\phi[4] ),
    .A2(net130),
    .Y(_0852_),
    .B1(net115));
 sg13cmos5l_nor3_1 _2845_ (.A(net157),
    .B(_0851_),
    .C(_0852_),
    .Y(_0083_));
 sg13cmos5l_a21oi_1 _2846_ (.A1(\phi[5] ),
    .A2(net127),
    .Y(_0853_),
    .B1(_0623_));
 sg13cmos5l_a21oi_1 _2847_ (.A1(\phi[5] ),
    .A2(net129),
    .Y(_0854_),
    .B1(net115));
 sg13cmos5l_nor3_1 _2848_ (.A(net156),
    .B(_0853_),
    .C(_0854_),
    .Y(_0084_));
 sg13cmos5l_a21oi_1 _2849_ (.A1(\phi[6] ),
    .A2(net127),
    .Y(_0855_),
    .B1(_0654_));
 sg13cmos5l_a21oi_1 _2850_ (.A1(\phi[6] ),
    .A2(net129),
    .Y(_0856_),
    .B1(net115));
 sg13cmos5l_nor3_1 _2851_ (.A(net156),
    .B(_0855_),
    .C(_0856_),
    .Y(_0085_));
 sg13cmos5l_a21oi_1 _2852_ (.A1(\phi[7] ),
    .A2(net127),
    .Y(_0857_),
    .B1(_0662_));
 sg13cmos5l_a21oi_1 _2853_ (.A1(\phi[7] ),
    .A2(net129),
    .Y(_0858_),
    .B1(net114));
 sg13cmos5l_nor3_1 _2854_ (.A(net155),
    .B(_0857_),
    .C(_0858_),
    .Y(_0086_));
 sg13cmos5l_nand2_1 _2855_ (.Y(_0859_),
    .A(\phi[8] ),
    .B(net127));
 sg13cmos5l_and2_1 _2856_ (.A(\phi[8] ),
    .B(net129),
    .X(_0860_));
 sg13cmos5l_o21ai_1 _2857_ (.B1(net150),
    .Y(_0861_),
    .A1(net114),
    .A2(_0860_));
 sg13cmos5l_a21oi_1 _2858_ (.A1(_0619_),
    .A2(_0859_),
    .Y(_0087_),
    .B1(_0861_));
 sg13cmos5l_a21oi_1 _2859_ (.A1(\phi[9] ),
    .A2(net127),
    .Y(_0862_),
    .B1(_0614_));
 sg13cmos5l_a21oi_1 _2860_ (.A1(\phi[9] ),
    .A2(net129),
    .Y(_0863_),
    .B1(net114));
 sg13cmos5l_nor3_1 _2861_ (.A(net155),
    .B(_0862_),
    .C(_0863_),
    .Y(_0088_));
 sg13cmos5l_a21oi_1 _2862_ (.A1(\phi[10] ),
    .A2(net127),
    .Y(_0864_),
    .B1(_0616_));
 sg13cmos5l_a21oi_1 _2863_ (.A1(\phi[10] ),
    .A2(net129),
    .Y(_0865_),
    .B1(net114));
 sg13cmos5l_nor3_1 _2864_ (.A(net155),
    .B(_0864_),
    .C(_0865_),
    .Y(_0089_));
 sg13cmos5l_a21oi_1 _2865_ (.A1(\phi[11] ),
    .A2(net127),
    .Y(_0866_),
    .B1(net111));
 sg13cmos5l_a21oi_1 _2866_ (.A1(\phi[11] ),
    .A2(net129),
    .Y(_0867_),
    .B1(net114));
 sg13cmos5l_nor3_1 _2867_ (.A(net156),
    .B(_0866_),
    .C(_0867_),
    .Y(_0090_));
 sg13cmos5l_nand2_1 _2868_ (.Y(_0868_),
    .A(_1188_),
    .B(_0607_));
 sg13cmos5l_nor2_1 _2869_ (.A(\u_pll.cbit[0] ),
    .B(_0868_),
    .Y(_0869_));
 sg13cmos5l_nand2_1 _2870_ (.Y(_0870_),
    .A(\u_pll.cbit[0] ),
    .B(_0868_));
 sg13cmos5l_nor2_1 _2871_ (.A(pll_start),
    .B(_0869_),
    .Y(_0871_));
 sg13cmos5l_a21oi_1 _2872_ (.A1(_0870_),
    .A2(_0871_),
    .Y(_0091_),
    .B1(net160));
 sg13cmos5l_nand3_1 _2873_ (.B(_0574_),
    .C(_0607_),
    .A(_1188_),
    .Y(_0872_));
 sg13cmos5l_a21oi_1 _2874_ (.A1(\u_pll.cbit[2] ),
    .A2(_0872_),
    .Y(_0873_),
    .B1(pll_start));
 sg13cmos5l_nor2_1 _2875_ (.A(net160),
    .B(_0873_),
    .Y(_0092_));
 sg13cmos5l_o21ai_1 _2876_ (.B1(net150),
    .Y(_0874_),
    .A1(net192),
    .A2(_0869_));
 sg13cmos5l_a21oi_1 _2877_ (.A1(net192),
    .A2(_0869_),
    .Y(_0093_),
    .B1(_0874_));
 sg13cmos5l_nand2_1 _2878_ (.Y(_0875_),
    .A(\u_pll.ticks[0] ),
    .B(net128));
 sg13cmos5l_nor2_1 _2879_ (.A(_1117_),
    .B(_0837_),
    .Y(_0876_));
 sg13cmos5l_nor2_1 _2880_ (.A(\ctrl[6] ),
    .B(\u_pll.warm ),
    .Y(_0877_));
 sg13cmos5l_nor3_1 _2881_ (.A(_0833_),
    .B(_0876_),
    .C(_0877_),
    .Y(_0878_));
 sg13cmos5l_xnor2_1 _2882_ (.Y(_0879_),
    .A(_1141_),
    .B(net154));
 sg13cmos5l_o21ai_1 _2883_ (.B1(_0879_),
    .Y(_0880_),
    .A1(_0609_),
    .A2(_0878_));
 sg13cmos5l_a21oi_1 _2884_ (.A1(_0875_),
    .A2(_0880_),
    .Y(_0094_),
    .B1(net157));
 sg13cmos5l_or3_1 _2885_ (.A(net183),
    .B(_1189_),
    .C(_0878_),
    .X(_0881_));
 sg13cmos5l_and3_1 _2886_ (.X(_0882_),
    .A(\u_pll.ticks[1] ),
    .B(\u_pll.ticks[0] ),
    .C(net154));
 sg13cmos5l_nand3_1 _2887_ (.B(\u_pll.ticks[0] ),
    .C(net154),
    .A(\u_pll.ticks[1] ),
    .Y(_0883_));
 sg13cmos5l_a21oi_1 _2888_ (.A1(\u_pll.ticks[0] ),
    .A2(net154),
    .Y(_0884_),
    .B1(\u_pll.ticks[1] ));
 sg13cmos5l_a22oi_1 _2889_ (.Y(_0885_),
    .B1(_0881_),
    .B2(_0883_),
    .A2(net128),
    .A1(\u_pll.ticks[1] ));
 sg13cmos5l_nor3_1 _2890_ (.A(net158),
    .B(_0884_),
    .C(_0885_),
    .Y(_0095_));
 sg13cmos5l_a21oi_1 _2891_ (.A1(\ctrl[6] ),
    .A2(_0831_),
    .Y(_0886_),
    .B1(\u_pll.warm ));
 sg13cmos5l_nor2_1 _2892_ (.A(_0833_),
    .B(_0886_),
    .Y(_0887_));
 sg13cmos5l_xnor2_1 _2893_ (.Y(_0888_),
    .A(\u_pll.ticks[2] ),
    .B(_0883_));
 sg13cmos5l_mux2_1 _2894_ (.A0(_0888_),
    .A1(\u_pll.ticks[2] ),
    .S(_0876_),
    .X(_0889_));
 sg13cmos5l_a22oi_1 _2895_ (.Y(_0890_),
    .B1(_0889_),
    .B2(_0887_),
    .A2(_0888_),
    .A1(_0609_));
 sg13cmos5l_nor2_1 _2896_ (.A(net158),
    .B(_0890_),
    .Y(_0096_));
 sg13cmos5l_nor3_1 _2897_ (.A(net183),
    .B(_1189_),
    .C(_0887_),
    .Y(_0891_));
 sg13cmos5l_and3_1 _2898_ (.X(_0892_),
    .A(\u_pll.ticks[2] ),
    .B(\u_pll.ticks[3] ),
    .C(_0882_));
 sg13cmos5l_a21oi_1 _2899_ (.A1(\u_pll.ticks[2] ),
    .A2(_0882_),
    .Y(_0893_),
    .B1(\u_pll.ticks[3] ));
 sg13cmos5l_or3_1 _2900_ (.A(_0891_),
    .B(_0892_),
    .C(_0893_),
    .X(_0894_));
 sg13cmos5l_a21oi_1 _2901_ (.A1(_0839_),
    .A2(_0894_),
    .Y(_0097_),
    .B1(net158));
 sg13cmos5l_nor2_1 _2902_ (.A(\u_pll.st[2] ),
    .B(_0887_),
    .Y(_0895_));
 sg13cmos5l_nand2_1 _2903_ (.Y(_0896_),
    .A(_1194_),
    .B(_0895_));
 sg13cmos5l_nand2_1 _2904_ (.Y(_0897_),
    .A(\u_pll.ticks[4] ),
    .B(_0892_));
 sg13cmos5l_xnor2_1 _2905_ (.Y(_0898_),
    .A(_1143_),
    .B(_0892_));
 sg13cmos5l_a21oi_1 _2906_ (.A1(_0896_),
    .A2(_0898_),
    .Y(_0899_),
    .B1(net128));
 sg13cmos5l_nor2_1 _2907_ (.A(net158),
    .B(_0899_),
    .Y(_0098_));
 sg13cmos5l_nor2_1 _2908_ (.A(_1144_),
    .B(_0897_),
    .Y(_0900_));
 sg13cmos5l_xnor2_1 _2909_ (.Y(_0901_),
    .A(_1144_),
    .B(_0897_));
 sg13cmos5l_a221oi_1 _2910_ (.B2(_0839_),
    .C1(net158),
    .B1(_0901_),
    .A1(_0608_),
    .Y(_0099_),
    .A2(_0886_));
 sg13cmos5l_o21ai_1 _2911_ (.B1(net151),
    .Y(_0902_),
    .A1(_1193_),
    .A2(_0896_));
 sg13cmos5l_xnor2_1 _2912_ (.Y(_0903_),
    .A(\u_pll.ticks[6] ),
    .B(_0900_));
 sg13cmos5l_a21oi_1 _2913_ (.A1(_0839_),
    .A2(_0903_),
    .Y(_0100_),
    .B1(_0902_));
 sg13cmos5l_a21o_1 _2914_ (.A2(_0900_),
    .A1(\u_pll.ticks[6] ),
    .B1(\u_pll.ticks[7] ),
    .X(_0904_));
 sg13cmos5l_nand3_1 _2915_ (.B(\u_pll.ticks[6] ),
    .C(_0900_),
    .A(\u_pll.ticks[7] ),
    .Y(_0905_));
 sg13cmos5l_nor2_1 _2916_ (.A(_0835_),
    .B(_0897_),
    .Y(_0906_));
 sg13cmos5l_a21oi_1 _2917_ (.A1(_0904_),
    .A2(_0905_),
    .Y(_0907_),
    .B1(net128));
 sg13cmos5l_nor3_1 _2918_ (.A(_1189_),
    .B(_1195_),
    .C(_0887_),
    .Y(_0908_));
 sg13cmos5l_nor3_1 _2919_ (.A(net158),
    .B(_0907_),
    .C(_0908_),
    .Y(_0101_));
 sg13cmos5l_nand2_1 _2920_ (.Y(_0909_),
    .A(\u_pll.ticks[8] ),
    .B(_0906_));
 sg13cmos5l_xnor2_1 _2921_ (.Y(_0910_),
    .A(\u_pll.ticks[8] ),
    .B(_0906_));
 sg13cmos5l_a21oi_1 _2922_ (.A1(_0839_),
    .A2(_0910_),
    .Y(_0102_),
    .B1(_0902_));
 sg13cmos5l_nor2_1 _2923_ (.A(_1176_),
    .B(_0905_),
    .Y(_0911_));
 sg13cmos5l_xor2_1 _2924_ (.B(_0909_),
    .A(\u_pll.ticks[9] ),
    .X(_0912_));
 sg13cmos5l_a21oi_1 _2925_ (.A1(_0839_),
    .A2(_0912_),
    .Y(_0103_),
    .B1(_0902_));
 sg13cmos5l_nand3b_1 _2926_ (.B(_0911_),
    .C(\u_pll.ticks[10] ),
    .Y(_0913_),
    .A_N(net130));
 sg13cmos5l_o21ai_1 _2927_ (.B1(_0913_),
    .Y(_0914_),
    .A1(\u_pll.ticks[10] ),
    .A2(_0911_));
 sg13cmos5l_nor2_1 _2928_ (.A(_0902_),
    .B(_0914_),
    .Y(_0104_));
 sg13cmos5l_nand2_1 _2929_ (.Y(_0915_),
    .A(net110),
    .B(_0761_));
 sg13cmos5l_a21oi_1 _2930_ (.A1(_0559_),
    .A2(_0763_),
    .Y(_0916_),
    .B1(_1147_));
 sg13cmos5l_nand2_1 _2931_ (.Y(_0917_),
    .A(_0915_),
    .B(_0916_));
 sg13cmos5l_nand4_1 _2932_ (.B(_1192_),
    .C(_0609_),
    .A(_1191_),
    .Y(_0918_),
    .D(_0917_));
 sg13cmos5l_inv_1 _2933_ (.Y(_0919_),
    .A(net107));
 sg13cmos5l_a21oi_1 _2934_ (.A1(_0487_),
    .A2(net106),
    .Y(_0920_),
    .B1(net433));
 sg13cmos5l_a21oi_1 _2935_ (.A1(net182),
    .A2(_0645_),
    .Y(_0921_),
    .B1(net109));
 sg13cmos5l_nor3_1 _2936_ (.A(net164),
    .B(_0920_),
    .C(_0921_),
    .Y(_0105_));
 sg13cmos5l_xnor2_1 _2937_ (.Y(_0922_),
    .A(_0644_),
    .B(_0646_));
 sg13cmos5l_a21oi_1 _2938_ (.A1(net182),
    .A2(_0922_),
    .Y(_0923_),
    .B1(net109));
 sg13cmos5l_o21ai_1 _2939_ (.B1(net169),
    .Y(_0924_),
    .A1(\u_pll.integ[1] ),
    .A2(net106));
 sg13cmos5l_nor2_1 _2940_ (.A(_0923_),
    .B(_0924_),
    .Y(_0106_));
 sg13cmos5l_o21ai_1 _2941_ (.B1(net182),
    .Y(_0925_),
    .A1(_0641_),
    .A2(_0647_));
 sg13cmos5l_a21oi_1 _2942_ (.A1(_0641_),
    .A2(_0647_),
    .Y(_0926_),
    .B1(_0925_));
 sg13cmos5l_mux2_1 _2943_ (.A0(_0926_),
    .A1(\u_pll.integ[2] ),
    .S(net109),
    .X(_0927_));
 sg13cmos5l_and2_1 _2944_ (.A(net169),
    .B(_0927_),
    .X(_0107_));
 sg13cmos5l_nor2_1 _2945_ (.A(\u_pll.integ[3] ),
    .B(_0919_),
    .Y(_0928_));
 sg13cmos5l_a21oi_1 _2946_ (.A1(net182),
    .A2(_0756_),
    .Y(_0929_),
    .B1(net109));
 sg13cmos5l_nor3_1 _2947_ (.A(net160),
    .B(_0928_),
    .C(_0929_),
    .Y(_0108_));
 sg13cmos5l_nor2_1 _2948_ (.A(\u_pll.integ[4] ),
    .B(net106),
    .Y(_0930_));
 sg13cmos5l_a21oi_1 _2949_ (.A1(net181),
    .A2(_0768_),
    .Y(_0931_),
    .B1(net109));
 sg13cmos5l_nor3_1 _2950_ (.A(net160),
    .B(_0930_),
    .C(_0931_),
    .Y(_0109_));
 sg13cmos5l_nor2_1 _2951_ (.A(\u_pll.integ[5] ),
    .B(net106),
    .Y(_0932_));
 sg13cmos5l_a21oi_1 _2952_ (.A1(net181),
    .A2(_0776_),
    .Y(_0933_),
    .B1(net108));
 sg13cmos5l_nor3_1 _2953_ (.A(net160),
    .B(_0932_),
    .C(_0933_),
    .Y(_0110_));
 sg13cmos5l_nor2_1 _2954_ (.A(_1147_),
    .B(_0783_),
    .Y(_0934_));
 sg13cmos5l_o21ai_1 _2955_ (.B1(net171),
    .Y(_0935_),
    .A1(net108),
    .A2(_0934_));
 sg13cmos5l_a21oi_1 _2956_ (.A1(_1127_),
    .A2(net108),
    .Y(_0111_),
    .B1(_0935_));
 sg13cmos5l_nor2_1 _2957_ (.A(\u_pll.integ[7] ),
    .B(net106),
    .Y(_0936_));
 sg13cmos5l_a21oi_1 _2958_ (.A1(net181),
    .A2(_0709_),
    .Y(_0937_),
    .B1(net108));
 sg13cmos5l_nor3_1 _2959_ (.A(net160),
    .B(_0936_),
    .C(_0937_),
    .Y(_0112_));
 sg13cmos5l_nor2_1 _2960_ (.A(net448),
    .B(net106),
    .Y(_0938_));
 sg13cmos5l_a21oi_1 _2961_ (.A1(net181),
    .A2(_0703_),
    .Y(_0939_),
    .B1(net107));
 sg13cmos5l_nor3_1 _2962_ (.A(net160),
    .B(_0938_),
    .C(_0939_),
    .Y(_0113_));
 sg13cmos5l_nor2_1 _2963_ (.A(_1147_),
    .B(_0696_),
    .Y(_0940_));
 sg13cmos5l_o21ai_1 _2964_ (.B1(net171),
    .Y(_0941_),
    .A1(net107),
    .A2(_0940_));
 sg13cmos5l_a21oi_1 _2965_ (.A1(_1125_),
    .A2(net107),
    .Y(_0114_),
    .B1(_0941_));
 sg13cmos5l_nor2_1 _2966_ (.A(_1147_),
    .B(_0699_),
    .Y(_0942_));
 sg13cmos5l_o21ai_1 _2967_ (.B1(net171),
    .Y(_0943_),
    .A1(net107),
    .A2(_0942_));
 sg13cmos5l_a21oi_1 _2968_ (.A1(_1124_),
    .A2(net107),
    .Y(_0115_),
    .B1(_0943_));
 sg13cmos5l_nor2_1 _2969_ (.A(\u_pll.integ[11] ),
    .B(net106),
    .Y(_0944_));
 sg13cmos5l_a21oi_1 _2970_ (.A1(net181),
    .A2(_0688_),
    .Y(_0945_),
    .B1(net107));
 sg13cmos5l_nor3_1 _2971_ (.A(net160),
    .B(_0944_),
    .C(_0945_),
    .Y(_0116_));
 sg13cmos5l_a21oi_1 _2972_ (.A1(net181),
    .A2(_0678_),
    .Y(_0946_),
    .B1(net107));
 sg13cmos5l_o21ai_1 _2973_ (.B1(net171),
    .Y(_0947_),
    .A1(\u_pll.integ[12] ),
    .A2(net106));
 sg13cmos5l_nor2_1 _2974_ (.A(_0946_),
    .B(_0947_),
    .Y(_0117_));
 sg13cmos5l_o21ai_1 _2975_ (.B1(net150),
    .Y(_0948_),
    .A1(net189),
    .A2(_1196_));
 sg13cmos5l_a21oi_1 _2976_ (.A1(_1196_),
    .A2(_0577_),
    .Y(_0118_),
    .B1(_0948_));
 sg13cmos5l_nor3_1 _2977_ (.A(_1176_),
    .B(_0830_),
    .C(_0835_),
    .Y(_0949_));
 sg13cmos5l_nor2_1 _2978_ (.A(\u_pll.ticks[10] ),
    .B(_0949_),
    .Y(_0950_));
 sg13cmos5l_nor2_1 _2979_ (.A(_1172_),
    .B(_0950_),
    .Y(_0951_));
 sg13cmos5l_a21oi_1 _2980_ (.A1(_0734_),
    .A2(_0951_),
    .Y(_0952_),
    .B1(net428));
 sg13cmos5l_nor2_1 _2981_ (.A(net157),
    .B(_0952_),
    .Y(_0119_));
 sg13cmos5l_nor2_1 _2982_ (.A(\u_pll.refdiv[0] ),
    .B(net164),
    .Y(_0120_));
 sg13cmos5l_o21ai_1 _2983_ (.B1(net170),
    .Y(_0953_),
    .A1(\u_pll.refdiv[0] ),
    .A2(\u_pll.refdiv[1] ));
 sg13cmos5l_a21oi_1 _2984_ (.A1(\u_pll.refdiv[0] ),
    .A2(net439),
    .Y(_0121_),
    .B1(_0953_));
 sg13cmos5l_a21oi_1 _2985_ (.A1(\u_pll.refdiv[0] ),
    .A2(\u_pll.refdiv[1] ),
    .Y(_0954_),
    .B1(net429));
 sg13cmos5l_nor3_1 _2986_ (.A(net164),
    .B(_1171_),
    .C(_0954_),
    .Y(_0122_));
 sg13cmos5l_nor2_1 _2987_ (.A(net164),
    .B(_0472_),
    .Y(_0123_));
 sg13cmos5l_nor2_1 _2988_ (.A(net164),
    .B(_0471_),
    .Y(_0124_));
 sg13cmos5l_nor2_1 _2989_ (.A(net164),
    .B(_0470_),
    .Y(_0125_));
 sg13cmos5l_nor2_1 _2990_ (.A(net164),
    .B(_0468_),
    .Y(_0126_));
 sg13cmos5l_and2_1 _2991_ (.A(net447),
    .B(net168),
    .X(_0127_));
 sg13cmos5l_and2_1 _2992_ (.A(\u_pll.gray_f[0] ),
    .B(net168),
    .X(_0128_));
 sg13cmos5l_and2_1 _2993_ (.A(\u_pll.gray_f[1] ),
    .B(net168),
    .X(_0129_));
 sg13cmos5l_and2_1 _2994_ (.A(\u_pll.gray_f[2] ),
    .B(net168),
    .X(_0130_));
 sg13cmos5l_and2_1 _2995_ (.A(\u_pll.gray_f[3] ),
    .B(net168),
    .X(_0131_));
 sg13cmos5l_and2_1 _2996_ (.A(\u_pll.bcnt[4] ),
    .B(net168),
    .X(_0132_));
 sg13cmos5l_and2_1 _2997_ (.A(net418),
    .B(net169),
    .X(_0133_));
 sg13cmos5l_and2_1 _2998_ (.A(net421),
    .B(net168),
    .X(_0134_));
 sg13cmos5l_and2_1 _2999_ (.A(net420),
    .B(net169),
    .X(_0135_));
 sg13cmos5l_and2_1 _3000_ (.A(net419),
    .B(net169),
    .X(_0136_));
 sg13cmos5l_and2_1 _3001_ (.A(net417),
    .B(net168),
    .X(_0137_));
 sg13cmos5l_nor2b_1 _3002_ (.A(\u_spi.sclk_s[2] ),
    .B_N(\u_spi.sclk_s[1] ),
    .Y(_0955_));
 sg13cmos5l_nor2b_1 _3003_ (.A(\u_spi.csn_s[1] ),
    .B_N(_0955_),
    .Y(_0956_));
 sg13cmos5l_and3_1 _3004_ (.X(_0957_),
    .A(\u_spi.cnt[1] ),
    .B(\u_spi.cnt[0] ),
    .C(net148));
 sg13cmos5l_nand2_1 _3005_ (.Y(_0958_),
    .A(\u_spi.cnt[2] ),
    .B(_0957_));
 sg13cmos5l_nor2_1 _3006_ (.A(\u_spi.cnt[3] ),
    .B(_0958_),
    .Y(_0959_));
 sg13cmos5l_o21ai_1 _3007_ (.B1(net174),
    .Y(_0960_),
    .A1(\addr[0] ),
    .A2(net120));
 sg13cmos5l_a21oi_1 _3008_ (.A1(_1111_),
    .A2(net120),
    .Y(_0138_),
    .B1(_0960_));
 sg13cmos5l_o21ai_1 _3009_ (.B1(net172),
    .Y(_0961_),
    .A1(\addr[1] ),
    .A2(net120));
 sg13cmos5l_a21oi_1 _3010_ (.A1(_1110_),
    .A2(net120),
    .Y(_0139_),
    .B1(_0961_));
 sg13cmos5l_o21ai_1 _3011_ (.B1(net178),
    .Y(_0962_),
    .A1(\addr[2] ),
    .A2(net120));
 sg13cmos5l_a21oi_1 _3012_ (.A1(_1109_),
    .A2(net120),
    .Y(_0140_),
    .B1(_0962_));
 sg13cmos5l_o21ai_1 _3013_ (.B1(net174),
    .Y(_0963_),
    .A1(\addr[3] ),
    .A2(net120));
 sg13cmos5l_a21oi_1 _3014_ (.A1(_1108_),
    .A2(net120),
    .Y(_0141_),
    .B1(_0963_));
 sg13cmos5l_nand2b_1 _3015_ (.Y(_0964_),
    .B(net179),
    .A_N(\u_spi.csn_s[1] ));
 sg13cmos5l_inv_1 _3016_ (.Y(_0965_),
    .A(_0964_));
 sg13cmos5l_nand2_1 _3017_ (.Y(_0966_),
    .A(net424),
    .B(\u_spi.cnt[3] ));
 sg13cmos5l_nor3_1 _3018_ (.A(_0958_),
    .B(_0964_),
    .C(net425),
    .Y(_0142_));
 sg13cmos5l_o21ai_1 _3019_ (.B1(_0965_),
    .Y(_0967_),
    .A1(\u_spi.cnt[0] ),
    .A2(_0955_));
 sg13cmos5l_a21oi_1 _3020_ (.A1(\u_spi.cnt[0] ),
    .A2(net148),
    .Y(_0143_),
    .B1(_0967_));
 sg13cmos5l_a21oi_1 _3021_ (.A1(\u_spi.cnt[0] ),
    .A2(net148),
    .Y(_0968_),
    .B1(net440));
 sg13cmos5l_nor3_1 _3022_ (.A(_0957_),
    .B(_0964_),
    .C(_0968_),
    .Y(_0144_));
 sg13cmos5l_o21ai_1 _3023_ (.B1(_0965_),
    .Y(_0969_),
    .A1(\u_spi.cnt[2] ),
    .A2(_0957_));
 sg13cmos5l_nor2b_1 _3024_ (.A(_0969_),
    .B_N(_0958_),
    .Y(_0145_));
 sg13cmos5l_xor2_1 _3025_ (.B(_0958_),
    .A(\u_spi.cnt[3] ),
    .X(_0970_));
 sg13cmos5l_nor2_1 _3026_ (.A(_0964_),
    .B(_0970_),
    .Y(_0146_));
 sg13cmos5l_nand2b_1 _3027_ (.Y(_0971_),
    .B(\addr[2] ),
    .A_N(\addr[3] ));
 sg13cmos5l_nor3_1 _3028_ (.A(_1120_),
    .B(_1121_),
    .C(_0971_),
    .Y(_0972_));
 sg13cmos5l_nor3_1 _3029_ (.A(_1120_),
    .B(\addr[0] ),
    .C(_0971_),
    .Y(_0973_));
 sg13cmos5l_nor4_1 _3030_ (.A(\addr[3] ),
    .B(\addr[2] ),
    .C(_1120_),
    .D(_1121_),
    .Y(_0974_));
 sg13cmos5l_nand2b_1 _3031_ (.Y(_0975_),
    .B(\addr[3] ),
    .A_N(\addr[2] ));
 sg13cmos5l_nand2_1 _3032_ (.Y(_0976_),
    .A(_1120_),
    .B(\addr[0] ));
 sg13cmos5l_nor2_1 _3033_ (.A(_0975_),
    .B(_0976_),
    .Y(_0977_));
 sg13cmos5l_nor4_1 _3034_ (.A(\addr[3] ),
    .B(\addr[2] ),
    .C(\addr[1] ),
    .D(\addr[0] ),
    .Y(_0978_));
 sg13cmos5l_and2_1 _3035_ (.A(\ctrl[0] ),
    .B(net152),
    .X(_0979_));
 sg13cmos5l_nor2_1 _3036_ (.A(_0971_),
    .B(_0976_),
    .Y(_0980_));
 sg13cmos5l_nor3_1 _3037_ (.A(\addr[1] ),
    .B(\addr[0] ),
    .C(_0975_),
    .Y(_0981_));
 sg13cmos5l_nor3_1 _3038_ (.A(\u_spi.cnt[2] ),
    .B(\u_spi.cnt[1] ),
    .C(\u_spi.csn_s[1] ),
    .Y(_0982_));
 sg13cmos5l_nor2b_1 _3039_ (.A(\u_spi.sclk_s[1] ),
    .B_N(\u_spi.sclk_s[2] ),
    .Y(_0983_));
 sg13cmos5l_nand4_1 _3040_ (.B(_1119_),
    .C(_0982_),
    .A(\u_spi.cnt[3] ),
    .Y(_0984_),
    .D(_0983_));
 sg13cmos5l_nor3_1 _3041_ (.A(\addr[1] ),
    .B(\addr[0] ),
    .C(_0971_),
    .Y(_0985_));
 sg13cmos5l_nor3_1 _3042_ (.A(\addr[3] ),
    .B(\addr[2] ),
    .C(_0976_),
    .Y(_0986_));
 sg13cmos5l_a221oi_1 _3043_ (.B2(\pll_coarse[0] ),
    .C1(_0979_),
    .B1(_0981_),
    .A1(\phi[0] ),
    .Y(_0987_),
    .A2(_0973_));
 sg13cmos5l_a22oi_1 _3044_ (.Y(_0988_),
    .B1(_0977_),
    .B2(\pll_fine[1] ),
    .A2(_0972_),
    .A1(\phi[8] ));
 sg13cmos5l_a22oi_1 _3045_ (.Y(_0989_),
    .B1(_0980_),
    .B2(lock_ok),
    .A2(net149),
    .A1(\chan_sel[0] ));
 sg13cmos5l_a21oi_1 _3046_ (.A1(\r_ndiv[0] ),
    .A2(net138),
    .Y(_0990_),
    .B1(net145));
 sg13cmos5l_nand3_1 _3047_ (.B(_0989_),
    .C(_0990_),
    .A(_0988_),
    .Y(_0991_));
 sg13cmos5l_a221oi_1 _3048_ (.B2(\r_manc[0] ),
    .C1(_0991_),
    .B1(_0985_),
    .A1(net89),
    .Y(_0992_),
    .A2(_0974_));
 sg13cmos5l_nor2_1 _3049_ (.A(_1113_),
    .B(net147),
    .Y(_0993_));
 sg13cmos5l_a21oi_1 _3050_ (.A1(\u_spi.mosi_s[1] ),
    .A2(net147),
    .Y(_0994_),
    .B1(_0993_));
 sg13cmos5l_a221oi_1 _3051_ (.B2(net145),
    .C1(net162),
    .B1(_0994_),
    .A1(_0987_),
    .Y(_0147_),
    .A2(_0992_));
 sg13cmos5l_and2_1 _3052_ (.A(\r_manc[1] ),
    .B(_0985_),
    .X(_0995_));
 sg13cmos5l_a221oi_1 _3053_ (.B2(hold),
    .C1(_0995_),
    .B1(_0980_),
    .A1(\ctrl[1] ),
    .Y(_0996_),
    .A2(net152));
 sg13cmos5l_a21oi_1 _3054_ (.A1(\phi[1] ),
    .A2(_0973_),
    .Y(_0997_),
    .B1(net145));
 sg13cmos5l_a22oi_1 _3055_ (.Y(_0998_),
    .B1(_0977_),
    .B2(\pll_fine[2] ),
    .A2(_0972_),
    .A1(\phi[9] ));
 sg13cmos5l_a22oi_1 _3056_ (.Y(_0999_),
    .B1(net138),
    .B2(\r_ndiv[1] ),
    .A2(_0981_),
    .A1(\pll_coarse[1] ));
 sg13cmos5l_nand3_1 _3057_ (.B(_0998_),
    .C(_0999_),
    .A(_0997_),
    .Y(_1000_));
 sg13cmos5l_a221oi_1 _3058_ (.B2(net90),
    .C1(_1000_),
    .B1(_0974_),
    .A1(\chan_sel[1] ),
    .Y(_1001_),
    .A2(_1208_));
 sg13cmos5l_mux2_1 _3059_ (.A0(_1112_),
    .A1(_1113_),
    .S(net148),
    .X(_1002_));
 sg13cmos5l_a221oi_1 _3060_ (.B2(net145),
    .C1(net162),
    .B1(_1002_),
    .A1(_0996_),
    .Y(_0148_),
    .A2(_1001_));
 sg13cmos5l_nand3_1 _3061_ (.B(_0279_),
    .C(_0980_),
    .A(_1150_),
    .Y(_1003_));
 sg13cmos5l_a22oi_1 _3062_ (.Y(_1004_),
    .B1(_0985_),
    .B2(\r_manc[2] ),
    .A2(_0972_),
    .A1(\phi[10] ));
 sg13cmos5l_nand2_1 _3063_ (.Y(_1005_),
    .A(_1003_),
    .B(_1004_));
 sg13cmos5l_a22oi_1 _3064_ (.Y(_1006_),
    .B1(net138),
    .B2(\r_ndiv[2] ),
    .A2(_0981_),
    .A1(\pll_coarse[2] ));
 sg13cmos5l_a21oi_1 _3065_ (.A1(\phi[2] ),
    .A2(_0973_),
    .Y(_1007_),
    .B1(net144));
 sg13cmos5l_a22oi_1 _3066_ (.Y(_1008_),
    .B1(net152),
    .B2(\ctrl[2] ),
    .A2(_1208_),
    .A1(\r_cfg[2] ));
 sg13cmos5l_a22oi_1 _3067_ (.Y(_1009_),
    .B1(_0977_),
    .B2(\pll_fine[3] ),
    .A2(_0974_),
    .A1(net91));
 sg13cmos5l_nand4_1 _3068_ (.B(_1007_),
    .C(_1008_),
    .A(_1006_),
    .Y(_1010_),
    .D(_1009_));
 sg13cmos5l_nor2_1 _3069_ (.A(_1005_),
    .B(_1010_),
    .Y(_1011_));
 sg13cmos5l_o21ai_1 _3070_ (.B1(net145),
    .Y(_1012_),
    .A1(_1111_),
    .A2(net148));
 sg13cmos5l_a21oi_1 _3071_ (.A1(\u_spi.sh[1] ),
    .A2(net148),
    .Y(_1013_),
    .B1(_1012_));
 sg13cmos5l_nor3_1 _3072_ (.A(net162),
    .B(_1011_),
    .C(_1013_),
    .Y(_0149_));
 sg13cmos5l_and2_1 _3073_ (.A(\r_manc[3] ),
    .B(_0985_),
    .X(_1014_));
 sg13cmos5l_a22oi_1 _3074_ (.Y(_1015_),
    .B1(net138),
    .B2(\r_ndiv[3] ),
    .A2(_0974_),
    .A1(net92));
 sg13cmos5l_a21oi_1 _3075_ (.A1(\r_cfg[3] ),
    .A2(net149),
    .Y(_1016_),
    .B1(net144));
 sg13cmos5l_a22oi_1 _3076_ (.Y(_1017_),
    .B1(net152),
    .B2(\ctrl[3] ),
    .A2(_0973_),
    .A1(\phi[3] ));
 sg13cmos5l_nand3_1 _3077_ (.B(_1016_),
    .C(_1017_),
    .A(_1015_),
    .Y(_1018_));
 sg13cmos5l_a221oi_1 _3078_ (.B2(\pll_coarse[3] ),
    .C1(_1018_),
    .B1(_0981_),
    .A1(\pll_fine[4] ),
    .Y(_1019_),
    .A2(_0977_));
 sg13cmos5l_a221oi_1 _3079_ (.B2(net14),
    .C1(_1014_),
    .B1(_0980_),
    .A1(\phi[11] ),
    .Y(_1020_),
    .A2(_0972_));
 sg13cmos5l_mux2_1 _3080_ (.A0(_1110_),
    .A1(_1111_),
    .S(net146),
    .X(_1021_));
 sg13cmos5l_a221oi_1 _3081_ (.B2(net144),
    .C1(net161),
    .B1(_1021_),
    .A1(_1019_),
    .Y(_0150_),
    .A2(_1020_));
 sg13cmos5l_a21oi_1 _3082_ (.A1(\phi[11] ),
    .A2(_0972_),
    .Y(_1022_),
    .B1(net144));
 sg13cmos5l_a22oi_1 _3083_ (.Y(_1023_),
    .B1(_0977_),
    .B2(\pll_fine[5] ),
    .A2(_0973_),
    .A1(\phi[4] ));
 sg13cmos5l_a22oi_1 _3084_ (.Y(_1024_),
    .B1(_0986_),
    .B2(\r_ndiv[4] ),
    .A2(_0974_),
    .A1(net93));
 sg13cmos5l_nand2_1 _3085_ (.Y(_1025_),
    .A(_1023_),
    .B(_1024_));
 sg13cmos5l_a22oi_1 _3086_ (.Y(_1026_),
    .B1(_0981_),
    .B2(\pll_coarse[4] ),
    .A2(net152),
    .A1(\ctrl[4] ));
 sg13cmos5l_a22oi_1 _3087_ (.Y(_1027_),
    .B1(_0985_),
    .B2(\r_manc[4] ),
    .A2(net149),
    .A1(\r_cfg[4] ));
 sg13cmos5l_nand3_1 _3088_ (.B(_1026_),
    .C(_1027_),
    .A(_1022_),
    .Y(_1028_));
 sg13cmos5l_nor2_1 _3089_ (.A(_1025_),
    .B(_1028_),
    .Y(_1029_));
 sg13cmos5l_o21ai_1 _3090_ (.B1(net144),
    .Y(_1030_),
    .A1(_1109_),
    .A2(net146));
 sg13cmos5l_a21oi_1 _3091_ (.A1(net451),
    .A2(net146),
    .Y(_1031_),
    .B1(_1030_));
 sg13cmos5l_nor3_1 _3092_ (.A(net161),
    .B(_1029_),
    .C(_1031_),
    .Y(_0151_));
 sg13cmos5l_a22oi_1 _3093_ (.Y(_1032_),
    .B1(net138),
    .B2(\r_ndiv[5] ),
    .A2(_0985_),
    .A1(\r_manc[5] ));
 sg13cmos5l_a22oi_1 _3094_ (.Y(_1033_),
    .B1(net152),
    .B2(\ctrl[5] ),
    .A2(_0973_),
    .A1(\phi[5] ));
 sg13cmos5l_a22oi_1 _3095_ (.Y(_1034_),
    .B1(_0977_),
    .B2(\pll_fine[6] ),
    .A2(net149),
    .A1(\r_cfg[5] ));
 sg13cmos5l_nand2_1 _3096_ (.Y(_1035_),
    .A(_1033_),
    .B(_1034_));
 sg13cmos5l_a22oi_1 _3097_ (.Y(_1036_),
    .B1(_0981_),
    .B2(\pll_coarse[5] ),
    .A2(_0974_),
    .A1(net96));
 sg13cmos5l_nand3_1 _3098_ (.B(_1032_),
    .C(_1036_),
    .A(_1022_),
    .Y(_1037_));
 sg13cmos5l_o21ai_1 _3099_ (.B1(net144),
    .Y(_1038_),
    .A1(_1108_),
    .A2(net146));
 sg13cmos5l_a21oi_1 _3100_ (.A1(net445),
    .A2(net146),
    .Y(_1039_),
    .B1(_1038_));
 sg13cmos5l_o21ai_1 _3101_ (.B1(net173),
    .Y(_1040_),
    .A1(_1035_),
    .A2(_1037_));
 sg13cmos5l_nor2_1 _3102_ (.A(_1039_),
    .B(_1040_),
    .Y(_0152_));
 sg13cmos5l_a22oi_1 _3103_ (.Y(_1041_),
    .B1(net138),
    .B2(\r_ndiv[6] ),
    .A2(_0973_),
    .A1(\phi[6] ));
 sg13cmos5l_a22oi_1 _3104_ (.Y(_1042_),
    .B1(net152),
    .B2(\ctrl[6] ),
    .A2(_0974_),
    .A1(net97));
 sg13cmos5l_a22oi_1 _3105_ (.Y(_1043_),
    .B1(_0977_),
    .B2(\pll_fine[7] ),
    .A2(net149),
    .A1(\r_cfg[6] ));
 sg13cmos5l_and2_1 _3106_ (.A(_1042_),
    .B(_1043_),
    .X(_1044_));
 sg13cmos5l_and3_1 _3107_ (.X(_1045_),
    .A(_1022_),
    .B(_1041_),
    .C(_1044_));
 sg13cmos5l_o21ai_1 _3108_ (.B1(net144),
    .Y(_1046_),
    .A1(_1107_),
    .A2(net146));
 sg13cmos5l_a21oi_1 _3109_ (.A1(\u_spi.sh[5] ),
    .A2(net146),
    .Y(_1047_),
    .B1(_1046_));
 sg13cmos5l_nor3_1 _3110_ (.A(net161),
    .B(_1045_),
    .C(_1047_),
    .Y(_0153_));
 sg13cmos5l_nand2_1 _3111_ (.Y(_1048_),
    .A(\r_ndiv[7] ),
    .B(net138));
 sg13cmos5l_a22oi_1 _3112_ (.Y(_1049_),
    .B1(net152),
    .B2(net187),
    .A2(_0977_),
    .A1(\pll_fine[8] ));
 sg13cmos5l_a22oi_1 _3113_ (.Y(_1050_),
    .B1(_0973_),
    .B2(\phi[7] ),
    .A2(net149),
    .A1(\r_cfg[7] ));
 sg13cmos5l_and4_1 _3114_ (.A(_1022_),
    .B(_1048_),
    .C(_1049_),
    .D(_1050_),
    .X(_1051_));
 sg13cmos5l_o21ai_1 _3115_ (.B1(net144),
    .Y(_1052_),
    .A1(_1115_),
    .A2(net146));
 sg13cmos5l_a21oi_1 _3116_ (.A1(net446),
    .A2(net147),
    .Y(_1053_),
    .B1(_1052_));
 sg13cmos5l_nor3_1 _3117_ (.A(net161),
    .B(_1051_),
    .C(_1053_),
    .Y(_0154_));
 sg13cmos5l_o21ai_1 _3118_ (.B1(net176),
    .Y(_1054_),
    .A1(\u_spi.wr ),
    .A2(_0959_));
 sg13cmos5l_a21oi_1 _3119_ (.A1(_1107_),
    .A2(_0959_),
    .Y(_0155_),
    .B1(_1054_));
 sg13cmos5l_and2_1 _3120_ (.A(net4),
    .B(net176),
    .X(_0156_));
 sg13cmos5l_and2_1 _3121_ (.A(net415),
    .B(net176),
    .X(_0157_));
 sg13cmos5l_and2_1 _3122_ (.A(net427),
    .B(net180),
    .X(_0158_));
 sg13cmos5l_nand2b_1 _3123_ (.Y(_0159_),
    .B(net179),
    .A_N(net2));
 sg13cmos5l_nand2b_1 _3124_ (.Y(_0160_),
    .B(net179),
    .A_N(net426));
 sg13cmos5l_and2_1 _3125_ (.A(net3),
    .B(net179),
    .X(_0161_));
 sg13cmos5l_and2_1 _3126_ (.A(net422),
    .B(net179),
    .X(_0162_));
 sg13cmos5l_nand2b_1 _3127_ (.Y(_1055_),
    .B(\trig_s[2] ),
    .A_N(trig_hi));
 sg13cmos5l_nand4_1 _3128_ (.B(\u_pll.warm ),
    .C(\u_pll.ticks[10] ),
    .A(_1117_),
    .Y(_1056_),
    .D(_0911_));
 sg13cmos5l_nor4_1 _3129_ (.A(net188),
    .B(\q[1] ),
    .C(\q[0] ),
    .D(net163),
    .Y(_1057_));
 sg13cmos5l_a21o_1 _3130_ (.A2(_1056_),
    .A1(_1055_),
    .B1(net188),
    .X(_1058_));
 sg13cmos5l_nor4_1 _3131_ (.A(\q[1] ),
    .B(\q[0] ),
    .C(net163),
    .D(_1058_),
    .Y(_0167_));
 sg13cmos5l_or3_1 _3132_ (.A(pkt_busy),
    .B(pkt_start),
    .C(busy_d),
    .X(_1059_));
 sg13cmos5l_o21ai_1 _3133_ (.B1(_0280_),
    .Y(_1060_),
    .A1(pll_start),
    .A2(_1148_));
 sg13cmos5l_o21ai_1 _3134_ (.B1(_1060_),
    .Y(_1061_),
    .A1(_1151_),
    .A2(_1198_));
 sg13cmos5l_nand2b_1 _3135_ (.Y(_1062_),
    .B(_1151_),
    .A_N(lock_ok));
 sg13cmos5l_a221oi_1 _3136_ (.B2(_0280_),
    .C1(_1061_),
    .B1(_1062_),
    .A1(_1150_),
    .Y(_1063_),
    .A2(_1059_));
 sg13cmos5l_nor2_1 _3137_ (.A(net165),
    .B(_1063_),
    .Y(_1064_));
 sg13cmos5l_or2_1 _3138_ (.X(_1065_),
    .B(trig_hi),
    .A(\u_pll.warm ));
 sg13cmos5l_a22oi_1 _3139_ (.Y(_1066_),
    .B1(_1065_),
    .B2(_1057_),
    .A2(_1064_),
    .A1(seq_dco));
 sg13cmos5l_nand2b_1 _3140_ (.Y(_0164_),
    .B(_1066_),
    .A_N(_0167_));
 sg13cmos5l_nand2_1 _3141_ (.Y(_1067_),
    .A(_1199_),
    .B(_1058_));
 sg13cmos5l_a21oi_1 _3142_ (.A1(\q[0] ),
    .A2(_1151_),
    .Y(_1068_),
    .B1(\q[1] ));
 sg13cmos5l_a21oi_1 _3143_ (.A1(_1067_),
    .A2(_1068_),
    .Y(_1069_),
    .B1(_1061_));
 sg13cmos5l_nor2_1 _3144_ (.A(net165),
    .B(_1069_),
    .Y(_0165_));
 sg13cmos5l_and2_1 _3145_ (.A(_1060_),
    .B(_1064_),
    .X(_0166_));
 sg13cmos5l_and4_1 _3146_ (.A(lock_ok),
    .B(hold),
    .C(net151),
    .D(_0281_),
    .X(_0168_));
 sg13cmos5l_o21ai_1 _3147_ (.B1(net7),
    .Y(_1070_),
    .A1(\q[1] ),
    .A2(\q[0] ));
 sg13cmos5l_nand3_1 _3148_ (.B(_1067_),
    .C(_1070_),
    .A(net180),
    .Y(_0169_));
 sg13cmos5l_o21ai_1 _3149_ (.B1(_1057_),
    .Y(_1071_),
    .A1(\u_pll.warm ),
    .A2(\ctrl[3] ));
 sg13cmos5l_nor2b_1 _3150_ (.A(_1071_),
    .B_N(_1056_),
    .Y(_0170_));
 sg13cmos5l_and2_1 _3151_ (.A(net5),
    .B(net170),
    .X(_0171_));
 sg13cmos5l_and2_1 _3152_ (.A(net416),
    .B(net176),
    .X(_0172_));
 sg13cmos5l_and2_1 _3153_ (.A(net431),
    .B(net176),
    .X(_0173_));
 sg13cmos5l_nand2b_1 _3154_ (.Y(_0174_),
    .B(net176),
    .A_N(net6));
 sg13cmos5l_nand2b_1 _3155_ (.Y(_0175_),
    .B(net176),
    .A_N(net423));
 sg13cmos5l_and2_1 _3156_ (.A(\u_spi.wr_stb ),
    .B(_0978_),
    .X(_1072_));
 sg13cmos5l_o21ai_1 _3157_ (.B1(net177),
    .Y(_1073_),
    .A1(\ctrl[0] ),
    .A2(net142));
 sg13cmos5l_a21oi_1 _3158_ (.A1(_1113_),
    .A2(net142),
    .Y(_0176_),
    .B1(_1073_));
 sg13cmos5l_o21ai_1 _3159_ (.B1(net177),
    .Y(_1074_),
    .A1(\ctrl[1] ),
    .A2(net142));
 sg13cmos5l_a21oi_1 _3160_ (.A1(_1112_),
    .A2(net143),
    .Y(_0177_),
    .B1(_1074_));
 sg13cmos5l_o21ai_1 _3161_ (.B1(net177),
    .Y(_1075_),
    .A1(\ctrl[2] ),
    .A2(net142));
 sg13cmos5l_a21oi_1 _3162_ (.A1(_1111_),
    .A2(net142),
    .Y(_0178_),
    .B1(_1075_));
 sg13cmos5l_o21ai_1 _3163_ (.B1(net178),
    .Y(_1076_),
    .A1(\ctrl[4] ),
    .A2(net143));
 sg13cmos5l_a21oi_1 _3164_ (.A1(_1109_),
    .A2(net143),
    .Y(_0179_),
    .B1(_1076_));
 sg13cmos5l_o21ai_1 _3165_ (.B1(net175),
    .Y(_1077_),
    .A1(\ctrl[5] ),
    .A2(net143));
 sg13cmos5l_a21oi_1 _3166_ (.A1(_1108_),
    .A2(net143),
    .Y(_0180_),
    .B1(_1077_));
 sg13cmos5l_o21ai_1 _3167_ (.B1(net177),
    .Y(_1078_),
    .A1(\ctrl[6] ),
    .A2(net143));
 sg13cmos5l_a21oi_1 _3168_ (.A1(_1107_),
    .A2(net143),
    .Y(_0181_),
    .B1(_1078_));
 sg13cmos5l_o21ai_1 _3169_ (.B1(net173),
    .Y(_1079_),
    .A1(net188),
    .A2(net142));
 sg13cmos5l_a21oi_1 _3170_ (.A1(_1115_),
    .A2(net142),
    .Y(_0182_),
    .B1(_1079_));
 sg13cmos5l_and3_1 _3171_ (.X(_0183_),
    .A(net444),
    .B(net173),
    .C(net142));
 sg13cmos5l_o21ai_1 _3172_ (.B1(net178),
    .Y(_1080_),
    .A1(\chan_sel[0] ),
    .A2(net141));
 sg13cmos5l_a21oi_1 _3173_ (.A1(_1113_),
    .A2(net141),
    .Y(_0184_),
    .B1(_1080_));
 sg13cmos5l_a21oi_1 _3174_ (.A1(\u_spi.sh[1] ),
    .A2(net141),
    .Y(_1081_),
    .B1(net163));
 sg13cmos5l_o21ai_1 _3175_ (.B1(_1081_),
    .Y(_0185_),
    .A1(_1116_),
    .A2(net141));
 sg13cmos5l_and2_1 _3176_ (.A(\u_spi.wr_stb ),
    .B(net138),
    .X(_1082_));
 sg13cmos5l_nand2_1 _3177_ (.Y(_1083_),
    .A(\u_spi.wr_stb ),
    .B(_0986_));
 sg13cmos5l_o21ai_1 _3178_ (.B1(net177),
    .Y(_1084_),
    .A1(_1113_),
    .A2(net126));
 sg13cmos5l_a21o_1 _3179_ (.A2(net126),
    .A1(\r_ndiv[0] ),
    .B1(_1084_),
    .X(_0192_));
 sg13cmos5l_a21oi_1 _3180_ (.A1(\r_ndiv[1] ),
    .A2(net126),
    .Y(_1085_),
    .B1(net162));
 sg13cmos5l_o21ai_1 _3181_ (.B1(_1085_),
    .Y(_0193_),
    .A1(_1112_),
    .A2(net126));
 sg13cmos5l_o21ai_1 _3182_ (.B1(net171),
    .Y(_1086_),
    .A1(\r_ndiv[2] ),
    .A2(_1082_));
 sg13cmos5l_a21oi_1 _3183_ (.A1(_1111_),
    .A2(_1082_),
    .Y(_0194_),
    .B1(_1086_));
 sg13cmos5l_a21oi_1 _3184_ (.A1(\r_ndiv[3] ),
    .A2(net126),
    .Y(_1087_),
    .B1(net161));
 sg13cmos5l_o21ai_1 _3185_ (.B1(_1087_),
    .Y(_0195_),
    .A1(_1110_),
    .A2(net126));
 sg13cmos5l_o21ai_1 _3186_ (.B1(net170),
    .Y(_1088_),
    .A1(_1109_),
    .A2(_1083_));
 sg13cmos5l_a21o_1 _3187_ (.A2(_1083_),
    .A1(\r_ndiv[4] ),
    .B1(_1088_),
    .X(_0196_));
 sg13cmos5l_o21ai_1 _3188_ (.B1(net173),
    .Y(_1089_),
    .A1(\r_ndiv[5] ),
    .A2(_1082_));
 sg13cmos5l_a21oi_1 _3189_ (.A1(_1108_),
    .A2(_1082_),
    .Y(_0197_),
    .B1(_1089_));
 sg13cmos5l_o21ai_1 _3190_ (.B1(net173),
    .Y(_1090_),
    .A1(\r_ndiv[6] ),
    .A2(_1082_));
 sg13cmos5l_a21oi_1 _3191_ (.A1(_1107_),
    .A2(_1082_),
    .Y(_0198_),
    .B1(_1090_));
 sg13cmos5l_a21oi_1 _3192_ (.A1(\r_ndiv[7] ),
    .A2(net126),
    .Y(_1091_),
    .B1(net161));
 sg13cmos5l_o21ai_1 _3193_ (.B1(_1091_),
    .Y(_0199_),
    .A1(_1115_),
    .A2(net126));
 sg13cmos5l_and2_1 _3194_ (.A(\u_spi.wr_stb ),
    .B(_0985_),
    .X(_1092_));
 sg13cmos5l_o21ai_1 _3195_ (.B1(net177),
    .Y(_1093_),
    .A1(\r_manc[0] ),
    .A2(net137));
 sg13cmos5l_a21oi_1 _3196_ (.A1(_1113_),
    .A2(net137),
    .Y(_0200_),
    .B1(_1093_));
 sg13cmos5l_o21ai_1 _3197_ (.B1(net177),
    .Y(_1094_),
    .A1(\r_manc[1] ),
    .A2(net137));
 sg13cmos5l_a21oi_1 _3198_ (.A1(_1112_),
    .A2(net137),
    .Y(_0201_),
    .B1(_1094_));
 sg13cmos5l_o21ai_1 _3199_ (.B1(net172),
    .Y(_1095_),
    .A1(\r_manc[2] ),
    .A2(net136));
 sg13cmos5l_a21oi_1 _3200_ (.A1(_1111_),
    .A2(net136),
    .Y(_0202_),
    .B1(_1095_));
 sg13cmos5l_o21ai_1 _3201_ (.B1(net172),
    .Y(_1096_),
    .A1(\r_manc[3] ),
    .A2(net136));
 sg13cmos5l_a21oi_1 _3202_ (.A1(_1110_),
    .A2(net136),
    .Y(_0203_),
    .B1(_1096_));
 sg13cmos5l_o21ai_1 _3203_ (.B1(net172),
    .Y(_1097_),
    .A1(\r_manc[4] ),
    .A2(net136));
 sg13cmos5l_a21oi_1 _3204_ (.A1(_1109_),
    .A2(net136),
    .Y(_0204_),
    .B1(_1097_));
 sg13cmos5l_a21oi_1 _3205_ (.A1(\u_spi.sh[5] ),
    .A2(net136),
    .Y(_1098_),
    .B1(net161));
 sg13cmos5l_o21ai_1 _3206_ (.B1(_1098_),
    .Y(_0205_),
    .A1(_1114_),
    .A2(net136));
 sg13cmos5l_and2_1 _3207_ (.A(\u_spi.wr_stb ),
    .B(_0974_),
    .X(_1099_));
 sg13cmos5l_o21ai_1 _3208_ (.B1(net170),
    .Y(_1100_),
    .A1(net89),
    .A2(net135));
 sg13cmos5l_a21oi_1 _3209_ (.A1(_1113_),
    .A2(net135),
    .Y(_0206_),
    .B1(_1100_));
 sg13cmos5l_o21ai_1 _3210_ (.B1(net170),
    .Y(_1101_),
    .A1(net90),
    .A2(net135));
 sg13cmos5l_a21oi_1 _3211_ (.A1(_1112_),
    .A2(net135),
    .Y(_0207_),
    .B1(_1101_));
 sg13cmos5l_o21ai_1 _3212_ (.B1(net170),
    .Y(_1102_),
    .A1(net91),
    .A2(net135));
 sg13cmos5l_a21oi_1 _3213_ (.A1(_1111_),
    .A2(net135),
    .Y(_0208_),
    .B1(_1102_));
 sg13cmos5l_o21ai_1 _3214_ (.B1(net172),
    .Y(_1103_),
    .A1(net92),
    .A2(net134));
 sg13cmos5l_a21oi_1 _3215_ (.A1(_1110_),
    .A2(net134),
    .Y(_0209_),
    .B1(_1103_));
 sg13cmos5l_o21ai_1 _3216_ (.B1(net171),
    .Y(_1104_),
    .A1(net93),
    .A2(net134));
 sg13cmos5l_a21oi_1 _3217_ (.A1(_1109_),
    .A2(net134),
    .Y(_0210_),
    .B1(_1104_));
 sg13cmos5l_o21ai_1 _3218_ (.B1(net172),
    .Y(_1105_),
    .A1(net96),
    .A2(net134));
 sg13cmos5l_a21oi_1 _3219_ (.A1(_1108_),
    .A2(net134),
    .Y(_0211_),
    .B1(_1105_));
 sg13cmos5l_o21ai_1 _3220_ (.B1(net172),
    .Y(_1106_),
    .A1(net97),
    .A2(net134));
 sg13cmos5l_a21oi_1 _3221_ (.A1(_1107_),
    .A2(net134),
    .Y(_0212_),
    .B1(_1106_));
 sg13cmos5l_buf_1 _3222_ (.A(net414),
    .X(_0017_));
 sg13cmos5l_inv_1 _3223_ (.Y(net41),
    .A(net56));
 sg13cmos5l_dfrbpq_1 _3224_ (.RESET_B(net210),
    .D(_0000_),
    .Q(\u_mds.gain_num[0] ),
    .CLK(clknet_leaf_10_clk));
 sg13cmos5l_tiehi _3224__211 (.L_HI(net210));
 sg13cmos5l_dfrbpq_1 _3225_ (.RESET_B(net211),
    .D(_0001_),
    .Q(\u_mds.gain_num[1] ),
    .CLK(clknet_leaf_10_clk));
 sg13cmos5l_tiehi _3225__212 (.L_HI(net211));
 sg13cmos5l_dfrbpq_1 _3226_ (.RESET_B(net212),
    .D(_0002_),
    .Q(\u_mds.gain_num[2] ),
    .CLK(clknet_leaf_10_clk));
 sg13cmos5l_tiehi _3226__213 (.L_HI(net212));
 sg13cmos5l_dfrbpq_1 _3227_ (.RESET_B(net213),
    .D(_0003_),
    .Q(\u_mds.gain_num[3] ),
    .CLK(clknet_leaf_10_clk));
 sg13cmos5l_tiehi _3227__214 (.L_HI(net213));
 sg13cmos5l_dfrbpq_1 _3228_ (.RESET_B(net214),
    .D(_0004_),
    .Q(\u_mds.gain_num[4] ),
    .CLK(clknet_leaf_11_clk));
 sg13cmos5l_tiehi _3228__215 (.L_HI(net214));
 sg13cmos5l_dfrbpq_1 _3229_ (.RESET_B(net407),
    .D(_0005_),
    .Q(\u_mds.gain_num[5] ),
    .CLK(clknet_leaf_11_clk));
 sg13cmos5l_tiehi _3229__408 (.L_HI(net407));
 sg13cmos5l_dfrbpq_1 _3230_ (.RESET_B(net209),
    .D(_0006_),
    .Q(\u_mds.gain_num[6] ),
    .CLK(clknet_leaf_10_clk));
 sg13cmos5l_tiehi _3230__210 (.L_HI(net209));
 sg13cmos5l_dfrbpq_1 _3231_ (.RESET_B(net395),
    .D(_0018_),
    .Q(\u_mds.gain_num[7] ),
    .CLK(clknet_leaf_11_clk));
 sg13cmos5l_tiehi _3231__396 (.L_HI(net395));
 sg13cmos5l_dfrbpq_1 _3232_ (.RESET_B(net394),
    .D(_0019_),
    .Q(\u_mds.gain_num[8] ),
    .CLK(clknet_leaf_11_clk));
 sg13cmos5l_tiehi _3232__395 (.L_HI(net394));
 sg13cmos5l_dfrbpq_1 _3233_ (.RESET_B(net393),
    .D(_0020_),
    .Q(\mds_out[0] ),
    .CLK(clknet_leaf_11_clk));
 sg13cmos5l_tiehi _3233__394 (.L_HI(net393));
 sg13cmos5l_dfrbpq_1 _3234_ (.RESET_B(net392),
    .D(_0021_),
    .Q(\mds_out[1] ),
    .CLK(clknet_leaf_11_clk));
 sg13cmos5l_tiehi _3234__393 (.L_HI(net392));
 sg13cmos5l_dfrbpq_1 _3235_ (.RESET_B(net391),
    .D(_0022_),
    .Q(\mds_out[2] ),
    .CLK(clknet_leaf_11_clk));
 sg13cmos5l_tiehi _3235__392 (.L_HI(net391));
 sg13cmos5l_dfrbpq_1 _3236_ (.RESET_B(net390),
    .D(_0023_),
    .Q(\mds_out[3] ),
    .CLK(clknet_leaf_11_clk));
 sg13cmos5l_tiehi _3236__391 (.L_HI(net390));
 sg13cmos5l_dfrbpq_1 _3237_ (.RESET_B(net389),
    .D(_0024_),
    .Q(\mds_out[4] ),
    .CLK(clknet_leaf_12_clk));
 sg13cmos5l_tiehi _3237__390 (.L_HI(net389));
 sg13cmos5l_dfrbpq_1 _3238_ (.RESET_B(net388),
    .D(_0025_),
    .Q(\u_mds.acc[0] ),
    .CLK(clknet_leaf_10_clk));
 sg13cmos5l_tiehi _3238__389 (.L_HI(net388));
 sg13cmos5l_dfrbpq_1 _3239_ (.RESET_B(net387),
    .D(_0026_),
    .Q(\u_mds.acc[1] ),
    .CLK(clknet_leaf_9_clk));
 sg13cmos5l_tiehi _3239__388 (.L_HI(net387));
 sg13cmos5l_dfrbpq_1 _3240_ (.RESET_B(net386),
    .D(_0027_),
    .Q(\u_mds.acc[2] ),
    .CLK(clknet_leaf_9_clk));
 sg13cmos5l_tiehi _3240__387 (.L_HI(net386));
 sg13cmos5l_dfrbpq_1 _3241_ (.RESET_B(net385),
    .D(_0028_),
    .Q(\u_mds.acc[3] ),
    .CLK(clknet_leaf_9_clk));
 sg13cmos5l_tiehi _3241__386 (.L_HI(net385));
 sg13cmos5l_dfrbpq_1 _3242_ (.RESET_B(net384),
    .D(_0029_),
    .Q(\u_mds.acc[4] ),
    .CLK(clknet_leaf_11_clk));
 sg13cmos5l_tiehi _3242__385 (.L_HI(net384));
 sg13cmos5l_dfrbpq_1 _3243_ (.RESET_B(net383),
    .D(_0030_),
    .Q(\u_mds.acc[5] ),
    .CLK(clknet_leaf_11_clk));
 sg13cmos5l_tiehi _3243__384 (.L_HI(net383));
 sg13cmos5l_dfrbpq_1 _3244_ (.RESET_B(net382),
    .D(_0031_),
    .Q(\u_mds.acc[6] ),
    .CLK(clknet_leaf_11_clk));
 sg13cmos5l_tiehi _3244__383 (.L_HI(net382));
 sg13cmos5l_dfrbpq_1 _3245_ (.RESET_B(net381),
    .D(_0032_),
    .Q(\u_mds.acc[7] ),
    .CLK(clknet_leaf_11_clk));
 sg13cmos5l_tiehi _3245__382 (.L_HI(net381));
 sg13cmos5l_dfrbpq_1 _3246_ (.RESET_B(net380),
    .D(_0033_),
    .Q(\lut_code[0] ),
    .CLK(clknet_leaf_8_clk));
 sg13cmos5l_tiehi _3246__381 (.L_HI(net380));
 sg13cmos5l_dfrbpq_1 _3247_ (.RESET_B(net378),
    .D(_0034_),
    .Q(\lut_code[1] ),
    .CLK(clknet_leaf_8_clk));
 sg13cmos5l_tiehi _3247__379 (.L_HI(net378));
 sg13cmos5l_dfrbpq_1 _3248_ (.RESET_B(net376),
    .D(_0035_),
    .Q(\lut_code[2] ),
    .CLK(clknet_leaf_9_clk));
 sg13cmos5l_tiehi _3248__377 (.L_HI(net376));
 sg13cmos5l_dfrbpq_1 _3249_ (.RESET_B(net374),
    .D(_0036_),
    .Q(\lut_code[3] ),
    .CLK(clknet_leaf_9_clk));
 sg13cmos5l_tiehi _3249__375 (.L_HI(net374));
 sg13cmos5l_dfrbpq_1 _3250_ (.RESET_B(net372),
    .D(_0037_),
    .Q(pkt_busy),
    .CLK(clknet_leaf_8_clk));
 sg13cmos5l_tiehi _3250__373 (.L_HI(net372));
 sg13cmos5l_dfrbpq_1 _3251_ (.RESET_B(net371),
    .D(_0038_),
    .Q(\u_pkt.aa_idx[0] ),
    .CLK(clknet_leaf_8_clk));
 sg13cmos5l_tiehi _3251__372 (.L_HI(net371));
 sg13cmos5l_dfrbpq_1 _3252_ (.RESET_B(net369),
    .D(_0039_),
    .Q(\u_pkt.aa_idx[1] ),
    .CLK(clknet_leaf_8_clk));
 sg13cmos5l_tiehi _3252__370 (.L_HI(net369));
 sg13cmos5l_dfrbpq_1 _3253_ (.RESET_B(net367),
    .D(_0040_),
    .Q(\u_pkt.aa_idx[2] ),
    .CLK(clknet_leaf_8_clk));
 sg13cmos5l_tiehi _3253__368 (.L_HI(net367));
 sg13cmos5l_dfrbpq_1 _3254_ (.RESET_B(net365),
    .D(_0041_),
    .Q(\u_pkt.bit_idx[3] ),
    .CLK(clknet_leaf_8_clk));
 sg13cmos5l_tiehi _3254__366 (.L_HI(net365));
 sg13cmos5l_dfrbpq_1 _3255_ (.RESET_B(net363),
    .D(_0042_),
    .Q(\u_pkt.bit_idx[4] ),
    .CLK(clknet_leaf_7_clk));
 sg13cmos5l_tiehi _3255__364 (.L_HI(net363));
 sg13cmos5l_dfrbpq_1 _3256_ (.RESET_B(net361),
    .D(_0043_),
    .Q(\u_pkt.bit_idx[5] ),
    .CLK(clknet_leaf_7_clk));
 sg13cmos5l_tiehi _3256__362 (.L_HI(net361));
 sg13cmos5l_dfrbpq_1 _3257_ (.RESET_B(net359),
    .D(_0044_),
    .Q(\u_pkt.bit_idx[6] ),
    .CLK(clknet_leaf_7_clk));
 sg13cmos5l_tiehi _3257__360 (.L_HI(net359));
 sg13cmos5l_dfrbpq_1 _3258_ (.RESET_B(net357),
    .D(_0045_),
    .Q(\u_pkt.bit_idx[7] ),
    .CLK(clknet_leaf_7_clk));
 sg13cmos5l_tiehi _3258__358 (.L_HI(net357));
 sg13cmos5l_dfrbpq_1 _3259_ (.RESET_B(net356),
    .D(_0046_),
    .Q(\u_pkt.clk_cnt[0] ),
    .CLK(clknet_leaf_9_clk));
 sg13cmos5l_tiehi _3259__357 (.L_HI(net356));
 sg13cmos5l_dfrbpq_1 _3260_ (.RESET_B(net354),
    .D(_0047_),
    .Q(\u_pkt.clk_cnt[1] ),
    .CLK(clknet_leaf_8_clk));
 sg13cmos5l_tiehi _3260__355 (.L_HI(net354));
 sg13cmos5l_dfrbpq_1 _3261_ (.RESET_B(net352),
    .D(_0048_),
    .Q(\u_pkt.clk_cnt[2] ),
    .CLK(clknet_leaf_8_clk));
 sg13cmos5l_tiehi _3261__353 (.L_HI(net352));
 sg13cmos5l_dfrbpq_1 _3262_ (.RESET_B(net350),
    .D(_0049_),
    .Q(\u_pkt.clk_cnt[3] ),
    .CLK(clknet_leaf_8_clk));
 sg13cmos5l_tiehi _3262__351 (.L_HI(net350));
 sg13cmos5l_dfrbpq_1 _3263_ (.RESET_B(net348),
    .D(_0050_),
    .Q(\u_pkt.b_prev ),
    .CLK(clknet_leaf_8_clk));
 sg13cmos5l_tiehi _3263__349 (.L_HI(net348));
 sg13cmos5l_dfrbpq_1 _3264_ (.RESET_B(net346),
    .D(_0051_),
    .Q(\u_pkt.b_cur ),
    .CLK(clknet_leaf_8_clk));
 sg13cmos5l_tiehi _3264__347 (.L_HI(net346));
 sg13cmos5l_dfrbpq_1 _3265_ (.RESET_B(net344),
    .D(_0052_),
    .Q(\u_pkt.b_next ),
    .CLK(clknet_leaf_8_clk));
 sg13cmos5l_tiehi _3265__345 (.L_HI(net344));
 sg13cmos5l_dfrbpq_1 _3266_ (.RESET_B(net342),
    .D(_0053_),
    .Q(\u_pkt.wlfsr[0] ),
    .CLK(clknet_leaf_7_clk));
 sg13cmos5l_tiehi _3266__343 (.L_HI(net342));
 sg13cmos5l_dfrbpq_1 _3267_ (.RESET_B(net340),
    .D(_0054_),
    .Q(\u_pkt.wlfsr[1] ),
    .CLK(clknet_leaf_6_clk));
 sg13cmos5l_tiehi _3267__341 (.L_HI(net340));
 sg13cmos5l_dfrbpq_1 _3268_ (.RESET_B(net338),
    .D(_0055_),
    .Q(\u_pkt.wlfsr[2] ),
    .CLK(clknet_leaf_7_clk));
 sg13cmos5l_tiehi _3268__339 (.L_HI(net338));
 sg13cmos5l_dfrbpq_1 _3269_ (.RESET_B(net336),
    .D(_0056_),
    .Q(\u_pkt.wlfsr[3] ),
    .CLK(clknet_leaf_7_clk));
 sg13cmos5l_tiehi _3269__337 (.L_HI(net336));
 sg13cmos5l_dfrbpq_1 _3270_ (.RESET_B(net334),
    .D(_0057_),
    .Q(\u_pkt.wlfsr[4] ),
    .CLK(clknet_leaf_7_clk));
 sg13cmos5l_tiehi _3270__335 (.L_HI(net334));
 sg13cmos5l_dfrbpq_1 _3271_ (.RESET_B(net332),
    .D(_0058_),
    .Q(\u_pkt.wlfsr[5] ),
    .CLK(clknet_leaf_7_clk));
 sg13cmos5l_tiehi _3271__333 (.L_HI(net332));
 sg13cmos5l_dfrbpq_1 _3272_ (.RESET_B(net330),
    .D(_0059_),
    .Q(\u_pkt.wlfsr[6] ),
    .CLK(clknet_leaf_7_clk));
 sg13cmos5l_tiehi _3272__331 (.L_HI(net330));
 sg13cmos5l_dfrbpq_1 _3273_ (.RESET_B(net328),
    .D(_0060_),
    .Q(\u_pkt.pre_cnt[1] ),
    .CLK(clknet_leaf_9_clk));
 sg13cmos5l_tiehi _3273__329 (.L_HI(net328));
 sg13cmos5l_dfrbpq_1 _3274_ (.RESET_B(net326),
    .D(_0061_),
    .Q(\u_pkt.pre_cnt[0] ),
    .CLK(clknet_leaf_8_clk));
 sg13cmos5l_tiehi _3274__327 (.L_HI(net326));
 sg13cmos5l_dfrbpq_1 _3275_ (.RESET_B(net324),
    .D(_0062_),
    .Q(\u_pkt.running ),
    .CLK(clknet_leaf_8_clk));
 sg13cmos5l_tiehi _3275__325 (.L_HI(net324));
 sg13cmos5l_dfrbpq_1 _3276_ (.RESET_B(net322),
    .D(_0063_),
    .Q(\pll_coarse[5] ),
    .CLK(clknet_leaf_13_clk));
 sg13cmos5l_tiehi _3276__323 (.L_HI(net322));
 sg13cmos5l_dfrbpq_1 _3277_ (.RESET_B(net320),
    .D(_0064_),
    .Q(\pll_coarse[0] ),
    .CLK(clknet_leaf_14_clk));
 sg13cmos5l_tiehi _3277__321 (.L_HI(net320));
 sg13cmos5l_dfrbpq_1 _3278_ (.RESET_B(net318),
    .D(_0065_),
    .Q(\pll_coarse[1] ),
    .CLK(clknet_leaf_12_clk));
 sg13cmos5l_tiehi _3278__319 (.L_HI(net318));
 sg13cmos5l_dfrbpq_1 _3279_ (.RESET_B(net316),
    .D(_0066_),
    .Q(\pll_coarse[2] ),
    .CLK(clknet_leaf_12_clk));
 sg13cmos5l_tiehi _3279__317 (.L_HI(net316));
 sg13cmos5l_dfrbpq_1 _3280_ (.RESET_B(net314),
    .D(_0067_),
    .Q(\pll_coarse[3] ),
    .CLK(clknet_leaf_12_clk));
 sg13cmos5l_tiehi _3280__315 (.L_HI(net314));
 sg13cmos5l_dfrbpq_1 _3281_ (.RESET_B(net312),
    .D(_0068_),
    .Q(\pll_coarse[4] ),
    .CLK(clknet_leaf_12_clk));
 sg13cmos5l_tiehi _3281__313 (.L_HI(net312));
 sg13cmos5l_dfrbpq_1 _3282_ (.RESET_B(net310),
    .D(_0069_),
    .Q(\pll_fine[0] ),
    .CLK(clknet_leaf_0_clk));
 sg13cmos5l_tiehi _3282__311 (.L_HI(net310));
 sg13cmos5l_dfrbpq_1 _3283_ (.RESET_B(net308),
    .D(_0070_),
    .Q(\pll_fine[1] ),
    .CLK(clknet_leaf_13_clk));
 sg13cmos5l_tiehi _3283__309 (.L_HI(net308));
 sg13cmos5l_dfrbpq_1 _3284_ (.RESET_B(net306),
    .D(_0071_),
    .Q(\pll_fine[2] ),
    .CLK(clknet_leaf_13_clk));
 sg13cmos5l_tiehi _3284__307 (.L_HI(net306));
 sg13cmos5l_dfrbpq_1 _3285_ (.RESET_B(net305),
    .D(_0072_),
    .Q(\pll_fine[3] ),
    .CLK(clknet_leaf_0_clk));
 sg13cmos5l_tiehi _3285__306 (.L_HI(net305));
 sg13cmos5l_dfrbpq_1 _3286_ (.RESET_B(net303),
    .D(_0073_),
    .Q(\pll_fine[4] ),
    .CLK(clknet_leaf_0_clk));
 sg13cmos5l_tiehi _3286__304 (.L_HI(net303));
 sg13cmos5l_dfrbpq_1 _3287_ (.RESET_B(net301),
    .D(_0074_),
    .Q(\pll_fine[5] ),
    .CLK(clknet_leaf_0_clk));
 sg13cmos5l_tiehi _3287__302 (.L_HI(net301));
 sg13cmos5l_dfrbpq_1 _3288_ (.RESET_B(net299),
    .D(_0075_),
    .Q(\pll_fine[6] ),
    .CLK(clknet_leaf_0_clk));
 sg13cmos5l_tiehi _3288__300 (.L_HI(net299));
 sg13cmos5l_dfrbpq_1 _3289_ (.RESET_B(net297),
    .D(_0076_),
    .Q(\pll_fine[7] ),
    .CLK(clknet_leaf_0_clk));
 sg13cmos5l_tiehi _3289__298 (.L_HI(net297));
 sg13cmos5l_dfrbpq_1 _3290_ (.RESET_B(net295),
    .D(_0077_),
    .Q(\pll_fine[8] ),
    .CLK(clknet_leaf_1_clk));
 sg13cmos5l_tiehi _3290__296 (.L_HI(net295));
 sg13cmos5l_dfrbpq_1 _3291_ (.RESET_B(net293),
    .D(_0078_),
    .Q(lock_ok),
    .CLK(clknet_leaf_2_clk));
 sg13cmos5l_tiehi _3291__294 (.L_HI(net293));
 sg13cmos5l_dfrbpq_1 _3292_ (.RESET_B(net291),
    .D(_0079_),
    .Q(\phi[0] ),
    .CLK(clknet_leaf_1_clk));
 sg13cmos5l_tiehi _3292__292 (.L_HI(net291));
 sg13cmos5l_dfrbpq_1 _3293_ (.RESET_B(net290),
    .D(_0080_),
    .Q(\phi[1] ),
    .CLK(clknet_leaf_1_clk));
 sg13cmos5l_tiehi _3293__291 (.L_HI(net290));
 sg13cmos5l_dfrbpq_1 _3294_ (.RESET_B(net289),
    .D(_0081_),
    .Q(\phi[2] ),
    .CLK(clknet_leaf_1_clk));
 sg13cmos5l_tiehi _3294__290 (.L_HI(net289));
 sg13cmos5l_dfrbpq_1 _3295_ (.RESET_B(net288),
    .D(_0082_),
    .Q(\phi[3] ),
    .CLK(clknet_leaf_1_clk));
 sg13cmos5l_tiehi _3295__289 (.L_HI(net288));
 sg13cmos5l_dfrbpq_1 _3296_ (.RESET_B(net287),
    .D(_0083_),
    .Q(\phi[4] ),
    .CLK(clknet_leaf_1_clk));
 sg13cmos5l_tiehi _3296__288 (.L_HI(net287));
 sg13cmos5l_dfrbpq_1 _3297_ (.RESET_B(net286),
    .D(_0084_),
    .Q(\phi[5] ),
    .CLK(clknet_leaf_1_clk));
 sg13cmos5l_tiehi _3297__287 (.L_HI(net286));
 sg13cmos5l_dfrbpq_1 _3298_ (.RESET_B(net285),
    .D(_0085_),
    .Q(\phi[6] ),
    .CLK(clknet_leaf_1_clk));
 sg13cmos5l_tiehi _3298__286 (.L_HI(net285));
 sg13cmos5l_dfrbpq_1 _3299_ (.RESET_B(net284),
    .D(_0086_),
    .Q(\phi[7] ),
    .CLK(clknet_leaf_14_clk));
 sg13cmos5l_tiehi _3299__285 (.L_HI(net284));
 sg13cmos5l_dfrbpq_1 _3300_ (.RESET_B(net283),
    .D(_0087_),
    .Q(\phi[8] ),
    .CLK(clknet_leaf_14_clk));
 sg13cmos5l_tiehi _3300__284 (.L_HI(net283));
 sg13cmos5l_dfrbpq_1 _3301_ (.RESET_B(net282),
    .D(_0088_),
    .Q(\phi[9] ),
    .CLK(clknet_leaf_13_clk));
 sg13cmos5l_tiehi _3301__283 (.L_HI(net282));
 sg13cmos5l_dfrbpq_1 _3302_ (.RESET_B(net281),
    .D(_0089_),
    .Q(\phi[10] ),
    .CLK(clknet_leaf_13_clk));
 sg13cmos5l_tiehi _3302__282 (.L_HI(net281));
 sg13cmos5l_dfrbpq_1 _3303_ (.RESET_B(net280),
    .D(_0090_),
    .Q(\phi[11] ),
    .CLK(clknet_leaf_13_clk));
 sg13cmos5l_tiehi _3303__281 (.L_HI(net280));
 sg13cmos5l_dfrbpq_1 _3304_ (.RESET_B(net279),
    .D(_0091_),
    .Q(\u_pll.cbit[0] ),
    .CLK(clknet_leaf_14_clk));
 sg13cmos5l_tiehi _3304__280 (.L_HI(net279));
 sg13cmos5l_dfrbpq_1 _3305_ (.RESET_B(net277),
    .D(_0092_),
    .Q(\u_pll.cbit[2] ),
    .CLK(clknet_leaf_14_clk));
 sg13cmos5l_tiehi _3305__278 (.L_HI(net277));
 sg13cmos5l_dfrbpq_1 _3306_ (.RESET_B(net275),
    .D(_0093_),
    .Q(\u_pll.cbit[1] ),
    .CLK(clknet_leaf_14_clk));
 sg13cmos5l_tiehi _3306__276 (.L_HI(net275));
 sg13cmos5l_dfrbpq_1 _3307_ (.RESET_B(net273),
    .D(_0094_),
    .Q(\u_pll.ticks[0] ),
    .CLK(clknet_leaf_2_clk));
 sg13cmos5l_tiehi _3307__274 (.L_HI(net273));
 sg13cmos5l_dfrbpq_1 _3308_ (.RESET_B(net272),
    .D(_0095_),
    .Q(\u_pll.ticks[1] ),
    .CLK(clknet_leaf_3_clk));
 sg13cmos5l_tiehi _3308__273 (.L_HI(net272));
 sg13cmos5l_dfrbpq_1 _3309_ (.RESET_B(net271),
    .D(_0096_),
    .Q(\u_pll.ticks[2] ),
    .CLK(clknet_leaf_2_clk));
 sg13cmos5l_tiehi _3309__272 (.L_HI(net271));
 sg13cmos5l_dfrbpq_1 _3310_ (.RESET_B(net270),
    .D(_0097_),
    .Q(\u_pll.ticks[3] ),
    .CLK(clknet_leaf_3_clk));
 sg13cmos5l_tiehi _3310__271 (.L_HI(net270));
 sg13cmos5l_dfrbpq_1 _3311_ (.RESET_B(net269),
    .D(_0098_),
    .Q(\u_pll.ticks[4] ),
    .CLK(clknet_leaf_3_clk));
 sg13cmos5l_tiehi _3311__270 (.L_HI(net269));
 sg13cmos5l_dfrbpq_1 _3312_ (.RESET_B(net268),
    .D(_0099_),
    .Q(\u_pll.ticks[5] ),
    .CLK(clknet_leaf_4_clk));
 sg13cmos5l_tiehi _3312__269 (.L_HI(net268));
 sg13cmos5l_dfrbpq_1 _3313_ (.RESET_B(net267),
    .D(_0100_),
    .Q(\u_pll.ticks[6] ),
    .CLK(clknet_leaf_4_clk));
 sg13cmos5l_tiehi _3313__268 (.L_HI(net267));
 sg13cmos5l_dfrbpq_1 _3314_ (.RESET_B(net266),
    .D(_0101_),
    .Q(\u_pll.ticks[7] ),
    .CLK(clknet_leaf_4_clk));
 sg13cmos5l_tiehi _3314__267 (.L_HI(net266));
 sg13cmos5l_dfrbpq_1 _3315_ (.RESET_B(net265),
    .D(_0102_),
    .Q(\u_pll.ticks[8] ),
    .CLK(clknet_leaf_4_clk));
 sg13cmos5l_tiehi _3315__266 (.L_HI(net265));
 sg13cmos5l_dfrbpq_1 _3316_ (.RESET_B(net264),
    .D(_0103_),
    .Q(\u_pll.ticks[9] ),
    .CLK(clknet_leaf_4_clk));
 sg13cmos5l_tiehi _3316__265 (.L_HI(net264));
 sg13cmos5l_dfrbpq_1 _3317_ (.RESET_B(net263),
    .D(_0104_),
    .Q(\u_pll.ticks[10] ),
    .CLK(clknet_leaf_4_clk));
 sg13cmos5l_tiehi _3317__264 (.L_HI(net263));
 sg13cmos5l_dfrbpq_1 _3318_ (.RESET_B(net262),
    .D(_0105_),
    .Q(\u_pll.integ[0] ),
    .CLK(clknet_leaf_2_clk));
 sg13cmos5l_tiehi _3318__263 (.L_HI(net262));
 sg13cmos5l_dfrbpq_1 _3319_ (.RESET_B(net260),
    .D(_0106_),
    .Q(\u_pll.integ[1] ),
    .CLK(clknet_leaf_2_clk));
 sg13cmos5l_tiehi _3319__261 (.L_HI(net260));
 sg13cmos5l_dfrbpq_1 _3320_ (.RESET_B(net258),
    .D(_0107_),
    .Q(\u_pll.integ[2] ),
    .CLK(clknet_leaf_2_clk));
 sg13cmos5l_tiehi _3320__259 (.L_HI(net258));
 sg13cmos5l_dfrbpq_1 _3321_ (.RESET_B(net256),
    .D(_0108_),
    .Q(\u_pll.integ[3] ),
    .CLK(clknet_leaf_2_clk));
 sg13cmos5l_tiehi _3321__257 (.L_HI(net256));
 sg13cmos5l_dfrbpq_1 _3322_ (.RESET_B(net254),
    .D(_0109_),
    .Q(\u_pll.integ[4] ),
    .CLK(clknet_leaf_0_clk));
 sg13cmos5l_tiehi _3322__255 (.L_HI(net254));
 sg13cmos5l_dfrbpq_1 _3323_ (.RESET_B(net252),
    .D(_0110_),
    .Q(\u_pll.integ[5] ),
    .CLK(clknet_leaf_0_clk));
 sg13cmos5l_tiehi _3323__253 (.L_HI(net252));
 sg13cmos5l_dfrbpq_1 _3324_ (.RESET_B(net250),
    .D(_0111_),
    .Q(\u_pll.integ[6] ),
    .CLK(clknet_leaf_0_clk));
 sg13cmos5l_tiehi _3324__251 (.L_HI(net250));
 sg13cmos5l_dfrbpq_1 _3325_ (.RESET_B(net248),
    .D(_0112_),
    .Q(\u_pll.integ[7] ),
    .CLK(clknet_leaf_0_clk));
 sg13cmos5l_tiehi _3325__249 (.L_HI(net248));
 sg13cmos5l_dfrbpq_1 _3326_ (.RESET_B(net246),
    .D(_0113_),
    .Q(\u_pll.integ[8] ),
    .CLK(clknet_leaf_0_clk));
 sg13cmos5l_tiehi _3326__247 (.L_HI(net246));
 sg13cmos5l_dfrbpq_1 _3327_ (.RESET_B(net244),
    .D(_0114_),
    .Q(\u_pll.integ[9] ),
    .CLK(clknet_leaf_14_clk));
 sg13cmos5l_tiehi _3327__245 (.L_HI(net244));
 sg13cmos5l_dfrbpq_1 _3328_ (.RESET_B(net242),
    .D(_0115_),
    .Q(\u_pll.integ[10] ),
    .CLK(clknet_leaf_14_clk));
 sg13cmos5l_tiehi _3328__243 (.L_HI(net242));
 sg13cmos5l_dfrbpq_1 _3329_ (.RESET_B(net241),
    .D(_0116_),
    .Q(\u_pll.integ[11] ),
    .CLK(clknet_leaf_14_clk));
 sg13cmos5l_tiehi _3329__242 (.L_HI(net241));
 sg13cmos5l_dfrbpq_1 _3330_ (.RESET_B(net239),
    .D(_0117_),
    .Q(\u_pll.integ[12] ),
    .CLK(clknet_leaf_14_clk));
 sg13cmos5l_tiehi _3330__240 (.L_HI(net239));
 sg13cmos5l_dfrbpq_1 _3331_ (.RESET_B(net237),
    .D(_0118_),
    .Q(\u_pll.reach ),
    .CLK(clknet_leaf_14_clk));
 sg13cmos5l_tiehi _3331__238 (.L_HI(net237));
 sg13cmos5l_dfrbpq_1 _3332_ (.RESET_B(net235),
    .D(_0119_),
    .Q(\u_pll.ovf ),
    .CLK(clknet_leaf_2_clk));
 sg13cmos5l_tiehi _3332__236 (.L_HI(net235));
 sg13cmos5l_dfrbpq_1 _3333_ (.RESET_B(net233),
    .D(_0120_),
    .Q(\u_pll.refdiv[0] ),
    .CLK(clknet_leaf_3_clk));
 sg13cmos5l_tiehi _3333__234 (.L_HI(net233));
 sg13cmos5l_dfrbpq_1 _3334_ (.RESET_B(net232),
    .D(_0121_),
    .Q(\u_pll.refdiv[1] ),
    .CLK(clknet_leaf_4_clk));
 sg13cmos5l_tiehi _3334__233 (.L_HI(net232));
 sg13cmos5l_dfrbpq_1 _3335_ (.RESET_B(net231),
    .D(_0122_),
    .Q(\u_pll.refdiv[2] ),
    .CLK(clknet_leaf_3_clk));
 sg13cmos5l_tiehi _3335__232 (.L_HI(net231));
 sg13cmos5l_dfrbpq_1 _3336_ (.RESET_B(net230),
    .D(_0123_),
    .Q(\u_pll.b_prev[0] ),
    .CLK(clknet_leaf_2_clk));
 sg13cmos5l_tiehi _3336__231 (.L_HI(net230));
 sg13cmos5l_dfrbpq_1 _3337_ (.RESET_B(net229),
    .D(_0124_),
    .Q(\u_pll.b_prev[1] ),
    .CLK(clknet_leaf_2_clk));
 sg13cmos5l_tiehi _3337__230 (.L_HI(net229));
 sg13cmos5l_dfrbpq_1 _3338_ (.RESET_B(net228),
    .D(_0125_),
    .Q(\u_pll.b_prev[2] ),
    .CLK(clknet_leaf_2_clk));
 sg13cmos5l_tiehi _3338__229 (.L_HI(net228));
 sg13cmos5l_dfrbpq_1 _3339_ (.RESET_B(net227),
    .D(_0126_),
    .Q(\u_pll.b_prev[3] ),
    .CLK(clknet_leaf_3_clk));
 sg13cmos5l_tiehi _3339__228 (.L_HI(net227));
 sg13cmos5l_dfrbpq_1 _3340_ (.RESET_B(net226),
    .D(_0127_),
    .Q(\u_pll.b_prev[4] ),
    .CLK(clknet_leaf_3_clk));
 sg13cmos5l_tiehi _3340__227 (.L_HI(net226));
 sg13cmos5l_dfrbpq_1 _3341_ (.RESET_B(net225),
    .D(_0128_),
    .Q(\u_pll.g_s1[0] ),
    .CLK(clknet_leaf_2_clk));
 sg13cmos5l_tiehi _3341__226 (.L_HI(net225));
 sg13cmos5l_dfrbpq_1 _3342_ (.RESET_B(net224),
    .D(_0129_),
    .Q(\u_pll.g_s1[1] ),
    .CLK(clknet_leaf_3_clk));
 sg13cmos5l_tiehi _3342__225 (.L_HI(net224));
 sg13cmos5l_dfrbpq_1 _3343_ (.RESET_B(net223),
    .D(_0130_),
    .Q(\u_pll.g_s1[2] ),
    .CLK(clknet_leaf_3_clk));
 sg13cmos5l_tiehi _3343__224 (.L_HI(net223));
 sg13cmos5l_dfrbpq_1 _3344_ (.RESET_B(net222),
    .D(_0131_),
    .Q(\u_pll.g_s1[3] ),
    .CLK(clknet_leaf_3_clk));
 sg13cmos5l_tiehi _3344__223 (.L_HI(net222));
 sg13cmos5l_dfrbpq_1 _3345_ (.RESET_B(net221),
    .D(_0132_),
    .Q(\u_pll.g_s1[4] ),
    .CLK(clknet_leaf_3_clk));
 sg13cmos5l_tiehi _3345__222 (.L_HI(net221));
 sg13cmos5l_dfrbpq_1 _3346_ (.RESET_B(net220),
    .D(_0133_),
    .Q(\u_pll.g_s2[0] ),
    .CLK(clknet_leaf_2_clk));
 sg13cmos5l_tiehi _3346__221 (.L_HI(net220));
 sg13cmos5l_dfrbpq_1 _3347_ (.RESET_B(net219),
    .D(_0134_),
    .Q(\u_pll.g_s2[1] ),
    .CLK(clknet_leaf_3_clk));
 sg13cmos5l_tiehi _3347__220 (.L_HI(net219));
 sg13cmos5l_dfrbpq_1 _3348_ (.RESET_B(net218),
    .D(_0135_),
    .Q(\u_pll.g_s2[2] ),
    .CLK(clknet_leaf_3_clk));
 sg13cmos5l_tiehi _3348__219 (.L_HI(net218));
 sg13cmos5l_dfrbpq_1 _3349_ (.RESET_B(net217),
    .D(_0136_),
    .Q(\u_pll.g_s2[3] ),
    .CLK(clknet_leaf_3_clk));
 sg13cmos5l_tiehi _3349__218 (.L_HI(net217));
 sg13cmos5l_dfrbpq_1 _3350_ (.RESET_B(net216),
    .D(_0137_),
    .Q(\u_pll.b_now[4] ),
    .CLK(clknet_leaf_3_clk));
 sg13cmos5l_tiehi _3350__217 (.L_HI(net216));
 sg13cmos5l_dfrbpq_1 _3351_ (.RESET_B(net215),
    .D(_0138_),
    .Q(\addr[0] ),
    .CLK(clknet_leaf_9_clk));
 sg13cmos5l_tiehi _3351__216 (.L_HI(net215));
 sg13cmos5l_dfrbpq_1 _3352_ (.RESET_B(net411),
    .D(_0139_),
    .Q(\addr[1] ),
    .CLK(clknet_leaf_10_clk));
 sg13cmos5l_tiehi _3352__412 (.L_HI(net411));
 sg13cmos5l_dfrbpq_1 _3353_ (.RESET_B(net406),
    .D(_0140_),
    .Q(\addr[2] ),
    .CLK(clknet_leaf_9_clk));
 sg13cmos5l_tiehi _3353__407 (.L_HI(net406));
 sg13cmos5l_dfrbpq_1 _3354_ (.RESET_B(net404),
    .D(_0141_),
    .Q(\addr[3] ),
    .CLK(clknet_leaf_10_clk));
 sg13cmos5l_tiehi _3354__405 (.L_HI(net404));
 sg13cmos5l_dfrbpq_1 _3355_ (.RESET_B(net402),
    .D(_0142_),
    .Q(\u_spi.wr_stb ),
    .CLK(clknet_leaf_6_clk));
 sg13cmos5l_tiehi _3355__403 (.L_HI(net402));
 sg13cmos5l_dfrbpq_1 _3356_ (.RESET_B(net401),
    .D(_0143_),
    .Q(\u_spi.cnt[0] ),
    .CLK(clknet_leaf_6_clk));
 sg13cmos5l_tiehi _3356__402 (.L_HI(net401));
 sg13cmos5l_dfrbpq_1 _3357_ (.RESET_B(net399),
    .D(_0144_),
    .Q(\u_spi.cnt[1] ),
    .CLK(clknet_leaf_7_clk));
 sg13cmos5l_tiehi _3357__400 (.L_HI(net399));
 sg13cmos5l_dfrbpq_1 _3358_ (.RESET_B(net397),
    .D(_0145_),
    .Q(\u_spi.cnt[2] ),
    .CLK(clknet_leaf_6_clk));
 sg13cmos5l_tiehi _3358__398 (.L_HI(net397));
 sg13cmos5l_dfrbpq_1 _3359_ (.RESET_B(net379),
    .D(_0146_),
    .Q(\u_spi.cnt[3] ),
    .CLK(clknet_leaf_6_clk));
 sg13cmos5l_tiehi _3359__380 (.L_HI(net379));
 sg13cmos5l_dfrbpq_1 _3360_ (.RESET_B(net375),
    .D(_0147_),
    .Q(\u_spi.sh[0] ),
    .CLK(clknet_leaf_5_clk));
 sg13cmos5l_tiehi _3360__376 (.L_HI(net375));
 sg13cmos5l_dfrbpq_1 _3361_ (.RESET_B(net370),
    .D(_0148_),
    .Q(\u_spi.sh[1] ),
    .CLK(clknet_leaf_5_clk));
 sg13cmos5l_tiehi _3361__371 (.L_HI(net370));
 sg13cmos5l_dfrbpq_1 _3362_ (.RESET_B(net366),
    .D(_0149_),
    .Q(\u_spi.sh[2] ),
    .CLK(clknet_leaf_5_clk));
 sg13cmos5l_tiehi _3362__367 (.L_HI(net366));
 sg13cmos5l_dfrbpq_1 _3363_ (.RESET_B(net362),
    .D(_0150_),
    .Q(\u_spi.sh[3] ),
    .CLK(clknet_leaf_13_clk));
 sg13cmos5l_tiehi _3363__363 (.L_HI(net362));
 sg13cmos5l_dfrbpq_1 _3364_ (.RESET_B(net358),
    .D(_0151_),
    .Q(\u_spi.sh[4] ),
    .CLK(clknet_leaf_10_clk));
 sg13cmos5l_tiehi _3364__359 (.L_HI(net358));
 sg13cmos5l_dfrbpq_1 _3365_ (.RESET_B(net355),
    .D(_0152_),
    .Q(\u_spi.sh[5] ),
    .CLK(clknet_leaf_12_clk));
 sg13cmos5l_tiehi _3365__356 (.L_HI(net355));
 sg13cmos5l_dfrbpq_1 _3366_ (.RESET_B(net351),
    .D(_0153_),
    .Q(\u_spi.sh[6] ),
    .CLK(clknet_leaf_10_clk));
 sg13cmos5l_tiehi _3366__352 (.L_HI(net351));
 sg13cmos5l_dfrbpq_1 _3367_ (.RESET_B(net347),
    .D(_0154_),
    .Q(net95),
    .CLK(clknet_leaf_10_clk));
 sg13cmos5l_tiehi _3367__348 (.L_HI(net347));
 sg13cmos5l_dfrbpq_1 _3368_ (.RESET_B(net343),
    .D(_0155_),
    .Q(\u_spi.wr ),
    .CLK(clknet_leaf_6_clk));
 sg13cmos5l_tiehi _3368__344 (.L_HI(net343));
 sg13cmos5l_dfrbpq_1 _3369_ (.RESET_B(net339),
    .D(_0156_),
    .Q(\u_spi.sclk_s[0] ),
    .CLK(clknet_leaf_6_clk));
 sg13cmos5l_tiehi _3369__340 (.L_HI(net339));
 sg13cmos5l_dfrbpq_1 _3370_ (.RESET_B(net337),
    .D(_0157_),
    .Q(\u_spi.sclk_s[1] ),
    .CLK(clknet_leaf_6_clk));
 sg13cmos5l_tiehi _3370__338 (.L_HI(net337));
 sg13cmos5l_dfrbpq_1 _3371_ (.RESET_B(net335),
    .D(_0158_),
    .Q(\u_spi.sclk_s[2] ),
    .CLK(clknet_leaf_6_clk));
 sg13cmos5l_tiehi _3371__336 (.L_HI(net335));
 sg13cmos5l_dfrbpq_1 _3372_ (.RESET_B(net333),
    .D(_0159_),
    .Q(\u_spi.csn_s[0] ),
    .CLK(clknet_leaf_7_clk));
 sg13cmos5l_tiehi _3372__334 (.L_HI(net333));
 sg13cmos5l_dfrbpq_1 _3373_ (.RESET_B(net331),
    .D(_0160_),
    .Q(\u_spi.csn_s[1] ),
    .CLK(clknet_leaf_7_clk));
 sg13cmos5l_tiehi _3373__332 (.L_HI(net331));
 sg13cmos5l_dfrbpq_1 _3374_ (.RESET_B(net329),
    .D(_0161_),
    .Q(\u_spi.mosi_s[0] ),
    .CLK(clknet_leaf_7_clk));
 sg13cmos5l_tiehi _3374__330 (.L_HI(net329));
 sg13cmos5l_dfrbpq_1 _3375_ (.RESET_B(net327),
    .D(_0162_),
    .Q(\u_spi.mosi_s[1] ),
    .CLK(clknet_leaf_7_clk));
 sg13cmos5l_tiehi _3375__328 (.L_HI(net327));
 sg13cmos5l_dfrbpq_1 _3376_ (.RESET_B(net325),
    .D(_0163_),
    .Q(busy_d),
    .CLK(clknet_leaf_9_clk));
 sg13cmos5l_tiehi _3376__326 (.L_HI(net325));
 sg13cmos5l_dfrbpq_1 _3377_ (.RESET_B(net323),
    .D(_0164_),
    .Q(seq_dco),
    .CLK(clknet_leaf_4_clk));
 sg13cmos5l_tiehi _3377__324 (.L_HI(net323));
 sg13cmos5l_dfrbpq_1 _3378_ (.RESET_B(net319),
    .D(_0165_),
    .Q(\q[0] ),
    .CLK(clknet_leaf_6_clk));
 sg13cmos5l_tiehi _3378__320 (.L_HI(net319));
 sg13cmos5l_dfrbpq_1 _3379_ (.RESET_B(net315),
    .D(_0166_),
    .Q(\q[1] ),
    .CLK(clknet_leaf_6_clk));
 sg13cmos5l_tiehi _3379__316 (.L_HI(net315));
 sg13cmos5l_dfrbpq_1 _3380_ (.RESET_B(net311),
    .D(_0167_),
    .Q(pll_start),
    .CLK(clknet_leaf_4_clk));
 sg13cmos5l_tiehi _3380__312 (.L_HI(net311));
 sg13cmos5l_dfrbpq_1 _3381_ (.RESET_B(net309),
    .D(_0168_),
    .Q(pkt_start),
    .CLK(clknet_leaf_6_clk));
 sg13cmos5l_tiehi _3381__310 (.L_HI(net309));
 sg13cmos5l_dfrbpq_1 _3382_ (.RESET_B(net307),
    .D(_0169_),
    .Q(net7),
    .CLK(clknet_leaf_6_clk));
 sg13cmos5l_tiehi _3382__308 (.L_HI(net307));
 sg13cmos5l_dfrbpq_1 _3383_ (.RESET_B(net304),
    .D(_0170_),
    .Q(\u_pll.warm ),
    .CLK(clknet_leaf_4_clk));
 sg13cmos5l_tiehi _3383__305 (.L_HI(net304));
 sg13cmos5l_dfrbpq_1 _3384_ (.RESET_B(net300),
    .D(_0171_),
    .Q(\trig_s[0] ),
    .CLK(clknet_leaf_4_clk));
 sg13cmos5l_tiehi _3384__301 (.L_HI(net300));
 sg13cmos5l_dfrbpq_1 _3385_ (.RESET_B(net298),
    .D(_0172_),
    .Q(trig_hi),
    .CLK(clknet_leaf_4_clk));
 sg13cmos5l_tiehi _3385__299 (.L_HI(net298));
 sg13cmos5l_dfrbpq_1 _3386_ (.RESET_B(net296),
    .D(_0173_),
    .Q(\trig_s[2] ),
    .CLK(clknet_leaf_4_clk));
 sg13cmos5l_tiehi _3386__297 (.L_HI(net296));
 sg13cmos5l_dfrbpq_1 _3387_ (.RESET_B(net294),
    .D(_0174_),
    .Q(\wl_s[0] ),
    .CLK(clknet_leaf_4_clk));
 sg13cmos5l_tiehi _3387__295 (.L_HI(net294));
 sg13cmos5l_dfrbpq_1 _3388_ (.RESET_B(net292),
    .D(_0175_),
    .Q(wireless),
    .CLK(clknet_leaf_6_clk));
 sg13cmos5l_tiehi _3388__293 (.L_HI(net292));
 sg13cmos5l_dfrbpq_1 _3389_ (.RESET_B(net278),
    .D(_0176_),
    .Q(\ctrl[0] ),
    .CLK(clknet_leaf_5_clk));
 sg13cmos5l_tiehi _3389__279 (.L_HI(net278));
 sg13cmos5l_dfrbpq_1 _3390_ (.RESET_B(net274),
    .D(_0177_),
    .Q(\ctrl[1] ),
    .CLK(clknet_leaf_5_clk));
 sg13cmos5l_tiehi _3390__275 (.L_HI(net274));
 sg13cmos5l_dfrbpq_1 _3391_ (.RESET_B(net259),
    .D(_0178_),
    .Q(\ctrl[2] ),
    .CLK(clknet_leaf_5_clk));
 sg13cmos5l_tiehi _3391__260 (.L_HI(net259));
 sg13cmos5l_dfrbpq_1 _3392_ (.RESET_B(net255),
    .D(_0179_),
    .Q(\ctrl[4] ),
    .CLK(clknet_leaf_9_clk));
 sg13cmos5l_tiehi _3392__256 (.L_HI(net255));
 sg13cmos5l_dfrbpq_1 _3393_ (.RESET_B(net251),
    .D(_0180_),
    .Q(\ctrl[5] ),
    .CLK(clknet_leaf_10_clk));
 sg13cmos5l_tiehi _3393__252 (.L_HI(net251));
 sg13cmos5l_dfrbpq_1 _3394_ (.RESET_B(net247),
    .D(_0181_),
    .Q(\ctrl[6] ),
    .CLK(clknet_leaf_5_clk));
 sg13cmos5l_tiehi _3394__248 (.L_HI(net247));
 sg13cmos5l_dfrbpq_1 _3395_ (.RESET_B(net243),
    .D(_0182_),
    .Q(\ctrl[7] ),
    .CLK(clknet_leaf_5_clk));
 sg13cmos5l_tiehi _3395__244 (.L_HI(net243));
 sg13cmos5l_dfrbpq_1 _3396_ (.RESET_B(net240),
    .D(_0183_),
    .Q(\ctrl[3] ),
    .CLK(clknet_leaf_1_clk));
 sg13cmos5l_tiehi _3396__241 (.L_HI(net240));
 sg13cmos5l_dfrbpq_1 _3397_ (.RESET_B(net238),
    .D(_0184_),
    .Q(\chan_sel[0] ),
    .CLK(clknet_leaf_9_clk));
 sg13cmos5l_tiehi _3397__239 (.L_HI(net238));
 sg13cmos5l_dfrbpq_1 _3398_ (.RESET_B(net234),
    .D(_0185_),
    .Q(\chan_sel[1] ),
    .CLK(clknet_leaf_5_clk));
 sg13cmos5l_tiehi _3398__235 (.L_HI(net234));
 sg13cmos5l_dfrbpq_1 _3399_ (.RESET_B(net410),
    .D(net122),
    .Q(\r_cfg[2] ),
    .CLK(clknet_leaf_10_clk));
 sg13cmos5l_tiehi _3399__411 (.L_HI(net410));
 sg13cmos5l_dfrbpq_1 _3400_ (.RESET_B(net403),
    .D(_0187_),
    .Q(\r_cfg[3] ),
    .CLK(clknet_leaf_12_clk));
 sg13cmos5l_tiehi _3400__404 (.L_HI(net403));
 sg13cmos5l_dfrbpq_1 _3401_ (.RESET_B(net398),
    .D(_0188_),
    .Q(\r_cfg[4] ),
    .CLK(clknet_leaf_12_clk));
 sg13cmos5l_tiehi _3401__399 (.L_HI(net398));
 sg13cmos5l_dfrbpq_1 _3402_ (.RESET_B(net377),
    .D(_0189_),
    .Q(\r_cfg[5] ),
    .CLK(clknet_leaf_12_clk));
 sg13cmos5l_tiehi _3402__378 (.L_HI(net377));
 sg13cmos5l_dfrbpq_1 _3403_ (.RESET_B(net368),
    .D(_0190_),
    .Q(\r_cfg[6] ),
    .CLK(clknet_leaf_10_clk));
 sg13cmos5l_tiehi _3403__369 (.L_HI(net368));
 sg13cmos5l_dfrbpq_1 _3404_ (.RESET_B(net360),
    .D(_0191_),
    .Q(\r_cfg[7] ),
    .CLK(clknet_leaf_10_clk));
 sg13cmos5l_tiehi _3404__361 (.L_HI(net360));
 sg13cmos5l_dfrbpq_1 _3405_ (.RESET_B(net353),
    .D(_0192_),
    .Q(\r_ndiv[0] ),
    .CLK(clknet_leaf_5_clk));
 sg13cmos5l_tiehi _3405__354 (.L_HI(net353));
 sg13cmos5l_dfrbpq_1 _3406_ (.RESET_B(net345),
    .D(_0193_),
    .Q(\r_ndiv[1] ),
    .CLK(clknet_leaf_1_clk));
 sg13cmos5l_tiehi _3406__346 (.L_HI(net345));
 sg13cmos5l_dfrbpq_1 _3407_ (.RESET_B(net321),
    .D(_0194_),
    .Q(\r_ndiv[2] ),
    .CLK(clknet_leaf_13_clk));
 sg13cmos5l_tiehi _3407__322 (.L_HI(net321));
 sg13cmos5l_dfrbpq_1 _3408_ (.RESET_B(net313),
    .D(_0195_),
    .Q(\r_ndiv[3] ),
    .CLK(clknet_leaf_1_clk));
 sg13cmos5l_tiehi _3408__314 (.L_HI(net313));
 sg13cmos5l_dfrbpq_1 _3409_ (.RESET_B(net302),
    .D(_0196_),
    .Q(\r_ndiv[4] ),
    .CLK(clknet_leaf_1_clk));
 sg13cmos5l_tiehi _3409__303 (.L_HI(net302));
 sg13cmos5l_dfrbpq_1 _3410_ (.RESET_B(net261),
    .D(_0197_),
    .Q(\r_ndiv[5] ),
    .CLK(clknet_leaf_13_clk));
 sg13cmos5l_tiehi _3410__262 (.L_HI(net261));
 sg13cmos5l_dfrbpq_1 _3411_ (.RESET_B(net253),
    .D(_0198_),
    .Q(\r_ndiv[6] ),
    .CLK(clknet_leaf_13_clk));
 sg13cmos5l_tiehi _3411__254 (.L_HI(net253));
 sg13cmos5l_dfrbpq_1 _3412_ (.RESET_B(net245),
    .D(_0199_),
    .Q(\r_ndiv[7] ),
    .CLK(clknet_leaf_1_clk));
 sg13cmos5l_tiehi _3412__246 (.L_HI(net245));
 sg13cmos5l_dfrbpq_1 _3413_ (.RESET_B(net236),
    .D(_0200_),
    .Q(\r_manc[0] ),
    .CLK(clknet_leaf_9_clk));
 sg13cmos5l_tiehi _3413__237 (.L_HI(net236));
 sg13cmos5l_dfrbpq_1 _3414_ (.RESET_B(net405),
    .D(_0201_),
    .Q(\r_manc[1] ),
    .CLK(clknet_leaf_9_clk));
 sg13cmos5l_tiehi _3414__406 (.L_HI(net405));
 sg13cmos5l_dfrbpq_1 _3415_ (.RESET_B(net396),
    .D(_0202_),
    .Q(\r_manc[2] ),
    .CLK(clknet_leaf_12_clk));
 sg13cmos5l_tiehi _3415__397 (.L_HI(net396));
 sg13cmos5l_dfrbpq_1 _3416_ (.RESET_B(net364),
    .D(_0203_),
    .Q(\r_manc[3] ),
    .CLK(clknet_leaf_12_clk));
 sg13cmos5l_tiehi _3416__365 (.L_HI(net364));
 sg13cmos5l_dfrbpq_1 _3417_ (.RESET_B(net349),
    .D(_0204_),
    .Q(\r_manc[4] ),
    .CLK(clknet_leaf_12_clk));
 sg13cmos5l_tiehi _3417__350 (.L_HI(net349));
 sg13cmos5l_dfrbpq_1 _3418_ (.RESET_B(net317),
    .D(_0205_),
    .Q(\r_manc[5] ),
    .CLK(clknet_leaf_12_clk));
 sg13cmos5l_tiehi _3418__318 (.L_HI(net317));
 sg13cmos5l_dfrbpq_1 _3419_ (.RESET_B(net276),
    .D(_0206_),
    .Q(net89),
    .CLK(clknet_leaf_5_clk));
 sg13cmos5l_tiehi _3419__277 (.L_HI(net276));
 sg13cmos5l_dfrbpq_1 _3420_ (.RESET_B(net249),
    .D(_0207_),
    .Q(net90),
    .CLK(clknet_leaf_5_clk));
 sg13cmos5l_tiehi _3420__250 (.L_HI(net249));
 sg13cmos5l_dfrbpq_1 _3421_ (.RESET_B(net),
    .D(_0208_),
    .Q(net91),
    .CLK(clknet_leaf_5_clk));
 sg13cmos5l_tiehi _3421__209 (.L_HI(net));
 sg13cmos5l_dfrbpq_1 _3422_ (.RESET_B(net373),
    .D(_0209_),
    .Q(net92),
    .CLK(clknet_leaf_13_clk));
 sg13cmos5l_tiehi _3422__374 (.L_HI(net373));
 sg13cmos5l_dfrbpq_1 _3423_ (.RESET_B(net341),
    .D(_0210_),
    .Q(net93),
    .CLK(clknet_leaf_13_clk));
 sg13cmos5l_tiehi _3423__342 (.L_HI(net341));
 sg13cmos5l_dfrbpq_1 _3424_ (.RESET_B(net257),
    .D(_0211_),
    .Q(net96),
    .CLK(clknet_leaf_12_clk));
 sg13cmos5l_tiehi _3424__258 (.L_HI(net257));
 sg13cmos5l_dfrbpq_1 _3425_ (.RESET_B(net408),
    .D(_0212_),
    .Q(net97),
    .CLK(clknet_leaf_13_clk));
 sg13cmos5l_tiehi _3425__409 (.L_HI(net408));
 sg13cmos5l_dfrbpq_1 _3426_ (.RESET_B(net409),
    .D(_0007_),
    .Q(\u_pll.st[1] ),
    .CLK(clknet_leaf_5_clk));
 sg13cmos5l_tiehi _3426__410 (.L_HI(net409));
 sg13cmos5l_dfrbpq_1 _3427_ (.RESET_B(net412),
    .D(_0008_),
    .Q(\u_pll.st[2] ),
    .CLK(clknet_leaf_2_clk));
 sg13cmos5l_tiehi _3427__413 (.L_HI(net412));
 sg13cmos5l_dfrbpq_1 _3428_ (.RESET_B(net400),
    .D(_0009_),
    .Q(hold),
    .CLK(clknet_leaf_5_clk));
 sg13cmos5l_tiehi _3428__401 (.L_HI(net400));
 sg13cmos5l_dfrbpq_1 _3429_ (.RESET_B(net208),
    .D(net413),
    .Q(_0014_),
    .CLK(clknet_leaf_4_clk));
 sg13cmos5l_tiehi _3429__414 (.L_HI(net413));
 sg13cmos5l_dfrbpq_1 _3430_ (.RESET_B(net208),
    .D(_0017_),
    .Q(_0015_),
    .CLK(clknet_leaf_4_clk));
 sg13cmos5l_dfrbpq_1 _3431_ (.RESET_B(net207),
    .D(_0010_),
    .Q(\u_pll.gray_f[0] ),
    .CLK(clknet_1_0__leaf_fdiv8));
 sg13cmos5l_dfrbpq_1 _3432_ (.RESET_B(net207),
    .D(_0011_),
    .Q(\u_pll.gray_f[1] ),
    .CLK(clknet_1_0__leaf_fdiv8));
 sg13cmos5l_dfrbpq_1 _3433_ (.RESET_B(net207),
    .D(_0012_),
    .Q(\u_pll.gray_f[2] ),
    .CLK(clknet_1_1__leaf_fdiv8));
 sg13cmos5l_dfrbpq_1 _3434_ (.RESET_B(net207),
    .D(_0013_),
    .Q(\u_pll.gray_f[3] ),
    .CLK(clknet_1_1__leaf_fdiv8));
 sg13cmos5l_dfrbpq_1 _3435_ (.RESET_B(net207),
    .D(\u_pll.bcnt_n[0] ),
    .Q(\u_pll.bcnt[0] ),
    .CLK(clknet_1_1__leaf_fdiv8));
 sg13cmos5l_dfrbpq_1 _3436_ (.RESET_B(net207),
    .D(\u_pll.bcnt_n[1] ),
    .Q(\u_pll.bcnt[1] ),
    .CLK(clknet_1_0__leaf_fdiv8));
 sg13cmos5l_dfrbpq_1 _3437_ (.RESET_B(net207),
    .D(\u_pll.bcnt_n[2] ),
    .Q(\u_pll.bcnt[2] ),
    .CLK(clknet_1_0__leaf_fdiv8));
 sg13cmos5l_dfrbpq_1 _3438_ (.RESET_B(net207),
    .D(\u_pll.bcnt_n[3] ),
    .Q(div16),
    .CLK(clknet_1_1__leaf_fdiv8));
 sg13cmos5l_dfrbpq_1 _3439_ (.RESET_B(net208),
    .D(\u_pll.bcnt_n[4] ),
    .Q(\u_pll.bcnt[4] ),
    .CLK(clknet_1_0__leaf_fdiv8));
 sg13cmos5l_buf_16 clkbuf_0_clk (.X(clknet_0_clk),
    .A(clk));
 sg13cmos5l_buf_16 clkbuf_0_fdiv8 (.X(clknet_0_fdiv8),
    .A(fdiv8));
 sg13cmos5l_buf_16 clkbuf_1_0__f_fdiv8 (.X(clknet_1_0__leaf_fdiv8),
    .A(clknet_0_fdiv8));
 sg13cmos5l_buf_16 clkbuf_1_1__f_fdiv8 (.X(clknet_1_1__leaf_fdiv8),
    .A(clknet_0_fdiv8));
 sg13cmos5l_buf_16 clkbuf_2_0__f_clk (.X(clknet_2_0__leaf_clk),
    .A(clknet_0_clk));
 sg13cmos5l_buf_16 clkbuf_2_1__f_clk (.X(clknet_2_1__leaf_clk),
    .A(clknet_0_clk));
 sg13cmos5l_buf_16 clkbuf_2_2__f_clk (.X(clknet_2_2__leaf_clk),
    .A(clknet_0_clk));
 sg13cmos5l_buf_16 clkbuf_2_3__f_clk (.X(clknet_2_3__leaf_clk),
    .A(clknet_0_clk));
 sg13cmos5l_buf_8 clkbuf_leaf_0_clk (.A(clknet_2_0__leaf_clk),
    .X(clknet_leaf_0_clk));
 sg13cmos5l_buf_8 clkbuf_leaf_10_clk (.A(clknet_2_2__leaf_clk),
    .X(clknet_leaf_10_clk));
 sg13cmos5l_buf_8 clkbuf_leaf_11_clk (.A(clknet_2_2__leaf_clk),
    .X(clknet_leaf_11_clk));
 sg13cmos5l_buf_8 clkbuf_leaf_12_clk (.A(clknet_2_2__leaf_clk),
    .X(clknet_leaf_12_clk));
 sg13cmos5l_buf_8 clkbuf_leaf_13_clk (.A(clknet_2_0__leaf_clk),
    .X(clknet_leaf_13_clk));
 sg13cmos5l_buf_8 clkbuf_leaf_14_clk (.A(clknet_2_0__leaf_clk),
    .X(clknet_leaf_14_clk));
 sg13cmos5l_buf_8 clkbuf_leaf_1_clk (.A(clknet_2_0__leaf_clk),
    .X(clknet_leaf_1_clk));
 sg13cmos5l_buf_8 clkbuf_leaf_2_clk (.A(clknet_2_1__leaf_clk),
    .X(clknet_leaf_2_clk));
 sg13cmos5l_buf_8 clkbuf_leaf_3_clk (.A(clknet_2_1__leaf_clk),
    .X(clknet_leaf_3_clk));
 sg13cmos5l_buf_8 clkbuf_leaf_4_clk (.A(clknet_2_1__leaf_clk),
    .X(clknet_leaf_4_clk));
 sg13cmos5l_buf_8 clkbuf_leaf_5_clk (.A(clknet_2_1__leaf_clk),
    .X(clknet_leaf_5_clk));
 sg13cmos5l_buf_8 clkbuf_leaf_6_clk (.A(clknet_2_3__leaf_clk),
    .X(clknet_leaf_6_clk));
 sg13cmos5l_buf_8 clkbuf_leaf_7_clk (.A(clknet_2_3__leaf_clk),
    .X(clknet_leaf_7_clk));
 sg13cmos5l_buf_8 clkbuf_leaf_8_clk (.A(clknet_2_3__leaf_clk),
    .X(clknet_leaf_8_clk));
 sg13cmos5l_buf_8 clkbuf_leaf_9_clk (.A(clknet_2_2__leaf_clk),
    .X(clknet_leaf_9_clk));
 sg13cmos5l_buf_8 clkload0 (.A(clknet_2_3__leaf_clk));
 sg13cmos5l_inv_2 clkload1 (.A(clknet_leaf_0_clk));
 sg13cmos5l_inv_1 clkload10 (.A(clknet_1_1__leaf_fdiv8));
 sg13cmos5l_inv_2 clkload2 (.A(clknet_leaf_14_clk));
 sg13cmos5l_inv_2 clkload3 (.A(clknet_leaf_2_clk));
 sg13cmos5l_inv_1 clkload4 (.A(clknet_leaf_3_clk));
 sg13cmos5l_inv_1 clkload5 (.A(clknet_leaf_5_clk));
 sg13cmos5l_inv_1 clkload6 (.A(clknet_leaf_9_clk));
 sg13cmos5l_buf_8 clkload7 (.A(clknet_leaf_11_clk));
 sg13cmos5l_inv_1 clkload8 (.A(clknet_leaf_12_clk));
 sg13cmos5l_inv_1 clkload9 (.A(clknet_leaf_6_clk));
 sg13cmos5l_buf_1 fanout105 (.A(_0755_),
    .X(net105));
 sg13cmos5l_buf_1 fanout106 (.A(_0919_),
    .X(net106));
 sg13cmos5l_buf_1 fanout107 (.A(net108),
    .X(net107));
 sg13cmos5l_buf_1 fanout108 (.A(net109),
    .X(net108));
 sg13cmos5l_buf_1 fanout109 (.A(_0918_),
    .X(net109));
 sg13cmos5l_buf_1 fanout110 (.A(_0558_),
    .X(net110));
 sg13cmos5l_buf_1 fanout111 (.A(_0558_),
    .X(net111));
 sg13cmos5l_buf_1 fanout112 (.A(_0616_),
    .X(net112));
 sg13cmos5l_buf_1 fanout113 (.A(_0614_),
    .X(net113));
 sg13cmos5l_buf_1 fanout114 (.A(_0842_),
    .X(net114));
 sg13cmos5l_buf_1 fanout115 (.A(_0842_),
    .X(net115));
 sg13cmos5l_buf_1 fanout116 (.A(_0610_),
    .X(net116));
 sg13cmos5l_buf_1 fanout117 (.A(_1236_),
    .X(net117));
 sg13cmos5l_buf_1 fanout118 (.A(_0188_),
    .X(net118));
 sg13cmos5l_buf_1 fanout119 (.A(_0191_),
    .X(net119));
 sg13cmos5l_buf_1 fanout120 (.A(_0959_),
    .X(net120));
 sg13cmos5l_buf_1 fanout121 (.A(net122),
    .X(net121));
 sg13cmos5l_buf_1 fanout122 (.A(_0186_),
    .X(net122));
 sg13cmos5l_buf_1 fanout123 (.A(net124),
    .X(net123));
 sg13cmos5l_buf_1 fanout124 (.A(_1217_),
    .X(net124));
 sg13cmos5l_buf_1 fanout125 (.A(_1213_),
    .X(net125));
 sg13cmos5l_buf_1 fanout126 (.A(_1083_),
    .X(net126));
 sg13cmos5l_buf_1 fanout127 (.A(_0838_),
    .X(net127));
 sg13cmos5l_buf_1 fanout128 (.A(_0838_),
    .X(net128));
 sg13cmos5l_buf_1 fanout129 (.A(_0834_),
    .X(net129));
 sg13cmos5l_buf_1 fanout130 (.A(_0834_),
    .X(net130));
 sg13cmos5l_buf_1 fanout131 (.A(_0419_),
    .X(net131));
 sg13cmos5l_buf_1 fanout132 (.A(_0325_),
    .X(net132));
 sg13cmos5l_buf_1 fanout133 (.A(_0325_),
    .X(net133));
 sg13cmos5l_buf_1 fanout134 (.A(_1099_),
    .X(net134));
 sg13cmos5l_buf_1 fanout135 (.A(_1099_),
    .X(net135));
 sg13cmos5l_buf_1 fanout136 (.A(_1092_),
    .X(net136));
 sg13cmos5l_buf_1 fanout137 (.A(_1092_),
    .X(net137));
 sg13cmos5l_buf_1 fanout138 (.A(_0986_),
    .X(net138));
 sg13cmos5l_buf_1 fanout139 (.A(_0227_),
    .X(net139));
 sg13cmos5l_buf_1 fanout140 (.A(net141),
    .X(net140));
 sg13cmos5l_buf_1 fanout141 (.A(_1209_),
    .X(net141));
 sg13cmos5l_buf_1 fanout142 (.A(net143),
    .X(net142));
 sg13cmos5l_buf_1 fanout143 (.A(_1072_),
    .X(net143));
 sg13cmos5l_buf_1 fanout144 (.A(_0984_),
    .X(net144));
 sg13cmos5l_buf_1 fanout145 (.A(_0984_),
    .X(net145));
 sg13cmos5l_buf_1 fanout146 (.A(net147),
    .X(net146));
 sg13cmos5l_buf_1 fanout147 (.A(net148),
    .X(net147));
 sg13cmos5l_buf_1 fanout148 (.A(_0956_),
    .X(net148));
 sg13cmos5l_buf_1 fanout149 (.A(_1208_),
    .X(net149));
 sg13cmos5l_buf_1 fanout150 (.A(_1169_),
    .X(net150));
 sg13cmos5l_buf_1 fanout151 (.A(_1169_),
    .X(net151));
 sg13cmos5l_buf_1 fanout152 (.A(_0978_),
    .X(net152));
 sg13cmos5l_buf_1 fanout153 (.A(net154),
    .X(net153));
 sg13cmos5l_buf_1 fanout154 (.A(_1171_),
    .X(net154));
 sg13cmos5l_buf_1 fanout155 (.A(net156),
    .X(net155));
 sg13cmos5l_buf_1 fanout156 (.A(_1170_),
    .X(net156));
 sg13cmos5l_buf_1 fanout157 (.A(_1170_),
    .X(net157));
 sg13cmos5l_buf_1 fanout158 (.A(_1170_),
    .X(net158));
 sg13cmos5l_buf_1 fanout159 (.A(net26),
    .X(net159));
 sg13cmos5l_buf_1 fanout160 (.A(net165),
    .X(net160));
 sg13cmos5l_buf_1 fanout161 (.A(net165),
    .X(net161));
 sg13cmos5l_buf_1 fanout162 (.A(net163),
    .X(net162));
 sg13cmos5l_buf_1 fanout163 (.A(net165),
    .X(net163));
 sg13cmos5l_buf_1 fanout164 (.A(net165),
    .X(net164));
 sg13cmos5l_buf_1 fanout165 (.A(_1149_),
    .X(net165));
 sg13cmos5l_buf_1 fanout166 (.A(net167),
    .X(net166));
 sg13cmos5l_buf_1 fanout167 (.A(_1122_),
    .X(net167));
 sg13cmos5l_buf_1 fanout168 (.A(net169),
    .X(net168));
 sg13cmos5l_buf_1 fanout169 (.A(net170),
    .X(net169));
 sg13cmos5l_buf_1 fanout170 (.A(net171),
    .X(net170));
 sg13cmos5l_buf_1 fanout171 (.A(_0015_),
    .X(net171));
 sg13cmos5l_buf_1 fanout172 (.A(net175),
    .X(net172));
 sg13cmos5l_buf_1 fanout173 (.A(net175),
    .X(net173));
 sg13cmos5l_buf_1 fanout174 (.A(net175),
    .X(net174));
 sg13cmos5l_buf_1 fanout175 (.A(_0015_),
    .X(net175));
 sg13cmos5l_buf_1 fanout176 (.A(net177),
    .X(net176));
 sg13cmos5l_buf_1 fanout177 (.A(net180),
    .X(net177));
 sg13cmos5l_buf_1 fanout178 (.A(net180),
    .X(net178));
 sg13cmos5l_buf_1 fanout179 (.A(net180),
    .X(net179));
 sg13cmos5l_buf_1 fanout180 (.A(_0015_),
    .X(net180));
 sg13cmos5l_buf_1 fanout181 (.A(net184),
    .X(net181));
 sg13cmos5l_buf_1 fanout182 (.A(net184),
    .X(net182));
 sg13cmos5l_buf_1 fanout183 (.A(net184),
    .X(net183));
 sg13cmos5l_buf_1 fanout184 (.A(\u_pll.st[1] ),
    .X(net184));
 sg13cmos5l_buf_1 fanout185 (.A(net187),
    .X(net185));
 sg13cmos5l_buf_1 fanout186 (.A(net187),
    .X(net186));
 sg13cmos5l_buf_1 fanout187 (.A(net188),
    .X(net187));
 sg13cmos5l_buf_1 fanout188 (.A(\ctrl[7] ),
    .X(net188));
 sg13cmos5l_buf_1 fanout189 (.A(net191),
    .X(net189));
 sg13cmos5l_buf_1 fanout190 (.A(net191),
    .X(net190));
 sg13cmos5l_buf_1 fanout191 (.A(\u_pll.reach ),
    .X(net191));
 sg13cmos5l_buf_1 fanout192 (.A(\u_pll.cbit[1] ),
    .X(net192));
 sg13cmos5l_buf_1 fanout193 (.A(\u_pkt.bit_idx[4] ),
    .X(net193));
 sg13cmos5l_buf_1 fanout194 (.A(net195),
    .X(net194));
 sg13cmos5l_buf_1 fanout195 (.A(\u_pkt.bit_idx[3] ),
    .X(net195));
 sg13cmos5l_buf_1 fanout196 (.A(net198),
    .X(net196));
 sg13cmos5l_buf_1 fanout197 (.A(net198),
    .X(net197));
 sg13cmos5l_buf_1 fanout198 (.A(\u_pkt.aa_idx[2] ),
    .X(net198));
 sg13cmos5l_buf_1 fanout199 (.A(\u_pkt.aa_idx[0] ),
    .X(net199));
 sg13cmos5l_buf_1 fanout200 (.A(net202),
    .X(net200));
 sg13cmos5l_buf_1 fanout201 (.A(net202),
    .X(net201));
 sg13cmos5l_buf_1 fanout202 (.A(\lut_code[2] ),
    .X(net202));
 sg13cmos5l_buf_1 fanout203 (.A(\lut_code[1] ),
    .X(net203));
 sg13cmos5l_buf_1 fanout204 (.A(net205),
    .X(net204));
 sg13cmos5l_buf_1 fanout205 (.A(net206),
    .X(net205));
 sg13cmos5l_buf_1 fanout206 (.A(\lut_code[0] ),
    .X(net206));
 sg13cmos5l_buf_1 fanout207 (.A(net208),
    .X(net207));
 sg13cmos5l_buf_1 fanout208 (.A(net1),
    .X(net208));
 sg13cmos5l_dlygate4sd2_1 hold415 (.A(_0014_),
    .X(net414));
 sg13cmos5l_dlygate4sd2_1 hold416 (.A(\u_spi.sclk_s[0] ),
    .X(net415));
 sg13cmos5l_dlygate4sd2_1 hold417 (.A(\trig_s[0] ),
    .X(net416));
 sg13cmos5l_dlygate4sd2_1 hold418 (.A(\u_pll.g_s1[4] ),
    .X(net417));
 sg13cmos5l_dlygate4sd2_1 hold419 (.A(\u_pll.g_s1[0] ),
    .X(net418));
 sg13cmos5l_dlygate4sd2_1 hold420 (.A(\u_pll.g_s1[3] ),
    .X(net419));
 sg13cmos5l_dlygate4sd2_1 hold421 (.A(\u_pll.g_s1[2] ),
    .X(net420));
 sg13cmos5l_dlygate4sd2_1 hold422 (.A(\u_pll.g_s1[1] ),
    .X(net421));
 sg13cmos5l_dlygate4sd2_1 hold423 (.A(\u_spi.mosi_s[0] ),
    .X(net422));
 sg13cmos5l_dlygate4sd2_1 hold424 (.A(\wl_s[0] ),
    .X(net423));
 sg13cmos5l_dlygate4sd2_1 hold425 (.A(\u_spi.wr ),
    .X(net424));
 sg13cmos5l_dlygate4sd2_1 hold426 (.A(_0966_),
    .X(net425));
 sg13cmos5l_dlygate4sd2_1 hold427 (.A(\u_spi.csn_s[0] ),
    .X(net426));
 sg13cmos5l_dlygate4sd2_1 hold428 (.A(\u_spi.sclk_s[1] ),
    .X(net427));
 sg13cmos5l_dlygate4sd2_1 hold429 (.A(\u_pll.ovf ),
    .X(net428));
 sg13cmos5l_dlygate4sd2_1 hold430 (.A(\u_pll.refdiv[2] ),
    .X(net429));
 sg13cmos5l_dlygate4sd2_1 hold431 (.A(\u_mds.acc[0] ),
    .X(net430));
 sg13cmos5l_dlygate4sd2_1 hold432 (.A(trig_hi),
    .X(net431));
 sg13cmos5l_dlygate4sd2_1 hold433 (.A(\u_pkt.wlfsr[5] ),
    .X(net432));
 sg13cmos5l_dlygate4sd2_1 hold434 (.A(\u_pll.integ[0] ),
    .X(net433));
 sg13cmos5l_dlygate4sd2_1 hold435 (.A(\u_pll.bcnt[2] ),
    .X(net434));
 sg13cmos5l_dlygate4sd2_1 hold436 (.A(\u_pkt.clk_cnt[0] ),
    .X(net435));
 sg13cmos5l_dlygate4sd2_1 hold437 (.A(\u_pll.bcnt[0] ),
    .X(net436));
 sg13cmos5l_dlygate4sd2_1 hold438 (.A(\u_pkt.wlfsr[4] ),
    .X(net437));
 sg13cmos5l_dlygate4sd2_1 hold439 (.A(\u_pll.bcnt[4] ),
    .X(net438));
 sg13cmos5l_dlygate4sd2_1 hold440 (.A(\u_pll.refdiv[1] ),
    .X(net439));
 sg13cmos5l_dlygate4sd2_1 hold441 (.A(\u_spi.cnt[1] ),
    .X(net440));
 sg13cmos5l_dlygate4sd2_1 hold442 (.A(\u_pkt.wlfsr[6] ),
    .X(net441));
 sg13cmos5l_dlygate4sd2_1 hold443 (.A(\u_pkt.wlfsr[2] ),
    .X(net442));
 sg13cmos5l_dlygate4sd2_1 hold444 (.A(\pll_fine[0] ),
    .X(net443));
 sg13cmos5l_dlygate4sd2_1 hold445 (.A(\u_spi.sh[3] ),
    .X(net444));
 sg13cmos5l_dlygate4sd2_1 hold446 (.A(\u_spi.sh[4] ),
    .X(net445));
 sg13cmos5l_dlygate4sd2_1 hold447 (.A(\u_spi.sh[6] ),
    .X(net446));
 sg13cmos5l_dlygate4sd2_1 hold448 (.A(\u_pll.b_now[4] ),
    .X(net447));
 sg13cmos5l_dlygate4sd2_1 hold449 (.A(\u_pll.integ[8] ),
    .X(net448));
 sg13cmos5l_dlygate4sd2_1 hold450 (.A(\pll_fine[1] ),
    .X(net449));
 sg13cmos5l_dlygate4sd2_1 hold451 (.A(\pll_coarse[3] ),
    .X(net450));
 sg13cmos5l_dlygate4sd2_1 hold452 (.A(\u_spi.sh[3] ),
    .X(net451));
 sg13cmos5l_buf_1 input1 (.A(rst_n),
    .X(net1));
 sg13cmos5l_buf_1 input2 (.A(spi_csn),
    .X(net2));
 sg13cmos5l_buf_1 input3 (.A(spi_mosi),
    .X(net3));
 sg13cmos5l_buf_1 input4 (.A(spi_sclk),
    .X(net4));
 sg13cmos5l_buf_1 input5 (.A(trig_a),
    .X(net5));
 sg13cmos5l_buf_1 input6 (.A(wireless_a),
    .X(net6));
 sg13cmos5l_buf_1 output10 (.A(net10),
    .X(coarse[2]));
 sg13cmos5l_buf_1 output100 (.A(net100),
    .X(tap_dac[2]));
 sg13cmos5l_buf_1 output101 (.A(net101),
    .X(tap_dac[3]));
 sg13cmos5l_buf_1 output102 (.A(net102),
    .X(tap_dac[4]));
 sg13cmos5l_buf_1 output103 (.A(net103),
    .X(tap_en));
 sg13cmos5l_buf_1 output104 (.A(net104),
    .X(tx_o));
 sg13cmos5l_buf_1 output11 (.A(net11),
    .X(coarse[3]));
 sg13cmos5l_buf_1 output12 (.A(net12),
    .X(coarse[4]));
 sg13cmos5l_buf_1 output13 (.A(net13),
    .X(coarse[5]));
 sg13cmos5l_buf_1 output14 (.A(net14),
    .X(dco_en));
 sg13cmos5l_buf_1 output15 (.A(net15),
    .X(f_a[0]));
 sg13cmos5l_buf_1 output16 (.A(net16),
    .X(f_a[1]));
 sg13cmos5l_buf_1 output17 (.A(net17),
    .X(f_a[2]));
 sg13cmos5l_buf_1 output18 (.A(net18),
    .X(f_a[3]));
 sg13cmos5l_buf_1 output19 (.A(net19),
    .X(f_a[4]));
 sg13cmos5l_buf_1 output20 (.A(net20),
    .X(fine[0]));
 sg13cmos5l_buf_1 output21 (.A(net21),
    .X(fine[1]));
 sg13cmos5l_buf_1 output22 (.A(net22),
    .X(fine[2]));
 sg13cmos5l_buf_1 output23 (.A(net23),
    .X(fine[3]));
 sg13cmos5l_buf_1 output24 (.A(net24),
    .X(fine[4]));
 sg13cmos5l_buf_1 output25 (.A(net25),
    .X(fine[5]));
 sg13cmos5l_buf_1 output26 (.A(net159),
    .X(fine[6]));
 sg13cmos5l_buf_1 output27 (.A(net27),
    .X(fine[7]));
 sg13cmos5l_buf_1 output28 (.A(net28),
    .X(fine[8]));
 sg13cmos5l_buf_1 output29 (.A(net29),
    .X(fine_th[0]));
 sg13cmos5l_buf_1 output30 (.A(net30),
    .X(fine_th[10]));
 sg13cmos5l_buf_1 output31 (.A(net31),
    .X(fine_th[11]));
 sg13cmos5l_buf_1 output32 (.A(net32),
    .X(fine_th[12]));
 sg13cmos5l_buf_1 output33 (.A(net33),
    .X(fine_th[13]));
 sg13cmos5l_buf_1 output34 (.A(net34),
    .X(fine_th[14]));
 sg13cmos5l_buf_1 output35 (.A(net35),
    .X(fine_th[1]));
 sg13cmos5l_buf_1 output36 (.A(net36),
    .X(fine_th[2]));
 sg13cmos5l_buf_1 output37 (.A(net37),
    .X(fine_th[3]));
 sg13cmos5l_buf_1 output38 (.A(net38),
    .X(fine_th[4]));
 sg13cmos5l_buf_1 output39 (.A(net39),
    .X(fine_th[5]));
 sg13cmos5l_buf_1 output40 (.A(net40),
    .X(fine_th[6]));
 sg13cmos5l_buf_1 output41 (.A(net41),
    .X(fine_th[7]));
 sg13cmos5l_buf_1 output42 (.A(net42),
    .X(fine_th[8]));
 sg13cmos5l_buf_1 output43 (.A(net43),
    .X(fine_th[9]));
 sg13cmos5l_buf_1 output44 (.A(net44),
    .X(ft_a[0]));
 sg13cmos5l_buf_1 output45 (.A(net45),
    .X(ft_a[10]));
 sg13cmos5l_buf_1 output46 (.A(net46),
    .X(ft_a[11]));
 sg13cmos5l_buf_1 output47 (.A(net47),
    .X(ft_a[12]));
 sg13cmos5l_buf_1 output48 (.A(net48),
    .X(ft_a[13]));
 sg13cmos5l_buf_1 output49 (.A(net49),
    .X(ft_a[14]));
 sg13cmos5l_buf_1 output50 (.A(net50),
    .X(ft_a[1]));
 sg13cmos5l_buf_1 output51 (.A(net51),
    .X(ft_a[2]));
 sg13cmos5l_buf_1 output52 (.A(net52),
    .X(ft_a[3]));
 sg13cmos5l_buf_1 output53 (.A(net53),
    .X(ft_a[4]));
 sg13cmos5l_buf_1 output54 (.A(net54),
    .X(ft_a[5]));
 sg13cmos5l_buf_1 output55 (.A(net55),
    .X(ft_a[6]));
 sg13cmos5l_buf_1 output56 (.A(net56),
    .X(ft_a[7]));
 sg13cmos5l_buf_1 output57 (.A(net57),
    .X(ft_a[8]));
 sg13cmos5l_buf_1 output58 (.A(net58),
    .X(ft_a[9]));
 sg13cmos5l_buf_1 output59 (.A(net59),
    .X(lock_o));
 sg13cmos5l_buf_1 output60 (.A(net60),
    .X(mod_code[0]));
 sg13cmos5l_buf_1 output61 (.A(net61),
    .X(mod_code[1]));
 sg13cmos5l_buf_1 output62 (.A(net62),
    .X(mod_code[2]));
 sg13cmos5l_buf_1 output63 (.A(net63),
    .X(mod_code[3]));
 sg13cmos5l_buf_1 output64 (.A(net64),
    .X(mod_code[4]));
 sg13cmos5l_buf_1 output65 (.A(net65),
    .X(mod_th[0]));
 sg13cmos5l_buf_1 output66 (.A(net66),
    .X(mod_th[10]));
 sg13cmos5l_buf_1 output67 (.A(net67),
    .X(mod_th[11]));
 sg13cmos5l_buf_1 output68 (.A(net68),
    .X(mod_th[12]));
 sg13cmos5l_buf_1 output69 (.A(net69),
    .X(mod_th[13]));
 sg13cmos5l_buf_1 output7 (.A(net7),
    .X(bias_sh));
 sg13cmos5l_buf_1 output70 (.A(net70),
    .X(mod_th[14]));
 sg13cmos5l_buf_1 output71 (.A(net71),
    .X(mod_th[15]));
 sg13cmos5l_buf_1 output72 (.A(net72),
    .X(mod_th[16]));
 sg13cmos5l_buf_1 output73 (.A(net73),
    .X(mod_th[17]));
 sg13cmos5l_buf_1 output74 (.A(net74),
    .X(mod_th[18]));
 sg13cmos5l_buf_1 output75 (.A(net75),
    .X(mod_th[19]));
 sg13cmos5l_buf_1 output76 (.A(net76),
    .X(mod_th[1]));
 sg13cmos5l_buf_1 output77 (.A(net77),
    .X(mod_th[20]));
 sg13cmos5l_buf_1 output78 (.A(net78),
    .X(mod_th[21]));
 sg13cmos5l_buf_1 output79 (.A(net79),
    .X(mod_th[2]));
 sg13cmos5l_buf_1 output8 (.A(net8),
    .X(coarse[0]));
 sg13cmos5l_buf_1 output80 (.A(net80),
    .X(mod_th[3]));
 sg13cmos5l_buf_1 output81 (.A(net81),
    .X(mod_th[4]));
 sg13cmos5l_buf_1 output82 (.A(net82),
    .X(mod_th[5]));
 sg13cmos5l_buf_1 output83 (.A(net83),
    .X(mod_th[6]));
 sg13cmos5l_buf_1 output84 (.A(net84),
    .X(mod_th[7]));
 sg13cmos5l_buf_1 output85 (.A(net85),
    .X(mod_th[8]));
 sg13cmos5l_buf_1 output86 (.A(net86),
    .X(mod_th[9]));
 sg13cmos5l_buf_1 output87 (.A(net87),
    .X(mon_en));
 sg13cmos5l_buf_1 output88 (.A(net88),
    .X(mon_o));
 sg13cmos5l_buf_1 output89 (.A(net89),
    .X(pa_dac[0]));
 sg13cmos5l_buf_1 output9 (.A(net9),
    .X(coarse[1]));
 sg13cmos5l_buf_1 output90 (.A(net90),
    .X(pa_dac[1]));
 sg13cmos5l_buf_1 output91 (.A(net91),
    .X(pa_dac[2]));
 sg13cmos5l_buf_1 output92 (.A(net92),
    .X(pa_dac[3]));
 sg13cmos5l_buf_1 output93 (.A(net93),
    .X(pa_dac[4]));
 sg13cmos5l_buf_1 output94 (.A(net94),
    .X(pa_en));
 sg13cmos5l_buf_1 output95 (.A(net95),
    .X(spi_miso));
 sg13cmos5l_buf_1 output96 (.A(net96),
    .X(sw0_en));
 sg13cmos5l_buf_1 output97 (.A(net97),
    .X(sw1_en));
 sg13cmos5l_buf_1 output98 (.A(net98),
    .X(tap_dac[0]));
 sg13cmos5l_buf_1 output99 (.A(net99),
    .X(tap_dac[1]));
endmodule
