#include "strata/q4lite/q4_ple.hpp"
extern "C" unsigned long long indices(const int32_t *last, int n, uint32_t *out, uint32_t *wrong) {
 strata::q4lite::PleHash h;
 h.init(3,8,10000000,248320,1234,0,248044);
 for(int i=0; i<n; ++i) h.rows(last+3*i+2,1,last+3*i,out+i*16);
 for(int j=0; j<n*16; ++j){
  auto k=j%16; auto size=h.vocab[k]; auto base=h.offset[k];
  wrong[j]=base+((out[j]-base+size/2)%size);
 }
 return h.total_rows;
}
