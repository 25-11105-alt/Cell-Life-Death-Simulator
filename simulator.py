import random
import time

class CellSimulator:
    def __init__(self):
        # 1. 세포 기본 상태 및 주기
        self.age = 0
        self.cell_cycle_stages = ['G1', 'S', 'G2', 'M']
        self.current_stage_idx = 0
        self.is_alive = True
        self.death_cause = None
        
        # 2. 사용자 조절 환경/자극 변수 (0.0 ~ 1.0)
        self.nutrient_level = 1.0       # 영양분 수준 (낮으면 오토파지 활성)
        self.dna_damage = 0.0           # DNA 손상도
        self.ros_level = 0.0            # 활성산소(ROS) 수준
        self.iron_concentration = 0.0   # 철 이온 농도
        self.gpx4_activity = 1.0        # GPX4 항산화 활성 (낮으면 페롭토시스 위험)
        self.infection_signal = 0.0     # 감염 신호 (높으면 파이롭토시스 위험)
        self.spindle_attachment = 1.0   # M기 방추사 부착 정상도 (낮으면 M기 정지)

        # 3. 체내 분자 활성도 (시뮬레이션 내부 계산용)
        self.autophagy_activity = 0.0
        self.caspase_3_9 = 0.0          # 아폽토시스 유도 카스파제
        self.caspase_1 = 0.0            # 파이롭토시스 유도 카스파제
        self.lipid_peroxidation = 0.0
        
        # 4. 히스토리 추적
        self.history = []
        self._record_state()

    def set_environment(self, nutrient=1.0, dna_dmg=0.0, ros=0.0, iron=0.0, gpx4=1.0, infect=0.0, spindle=1.0):
        """사용자가 외부 환경 변수를 주입하는 함수"""
        self.nutrient_level = max(0.0, min(1.0, nutrient))
        self.dna_damage = max(0.0, min(1.0, dna_dmg))
        self.ros_level = max(0.0, min(1.0, ros))
        self.iron_concentration = max(0.0, min(1.0, iron))
        self.gpx4_activity = max(0.0, min(1.0, gpx4))
        self.infection_signal = max(0.0, min(1.0, infect))
        self.spindle_attachment = max(0.0, min(1.0, spindle))

    def update_molecular_signals(self):
        """환경 변수에 따른 세포 내 분자 신호 변화 및 스위치 메커니즘 계산"""
        # 오토파지: 영양분이 낮고 DNA 손상이 적당할 때 활성화
        if self.nutrient_level < 0.4 and self.dna_damage < 0.6:
            self.autophagy_activity = (1.0 - self.nutrient_level) * 0.8
        else:
            self.autophagy_activity *= 0.5 # 감소
            
        # 지질 과산화: ROS가 높고 GPX4가 낮을 때 유도
        self.lipid_peroxidation = self.ros_level * (1.0 - self.gpx4_activity) * 1.2
        
        # Caspase-3/9 (아폽토시스): DNA 손상 및 ROS에 의해 축적
        self.caspase_3_9 = (self.dna_damage * 0.7) + (self.ros_level * 0.5)
        if self.caspase_3_9 > 0.5:
            self.autophagy_activity = 0.0  # 오토파지 생존 경로 차단

        # Caspase-1 (파이롭토시스): 감염 신호에 의해 인플라마좀 형성 후 활성화
        self.caspase_1 = self.infection_signal * 1.5

    def check_checkpoints(self):
        """세포주기 체크포인트 통과 여부 검사"""
        current_stage = self.cell_cycle_stages[self.current_stage_idx]
        
        if current_stage == 'G1' and self.dna_damage > 0.5:
            self.dna_damage = max(0.0, self.dna_damage - 0.2) # 복구 시도
            return False
            
        if current_stage == 'G2' and self.dna_damage > 0.3:
            self.dna_damage = max(0.0, self.dna_damage - 0.3)
            return False
            
        if current_stage == 'M' and self.spindle_attachment < 0.8:
            return False
            
        return True

    def evaluate_cell_fate(self):
        """임계값 분석을 통한 세포의 사멸 운명 결정"""
        # 1. 파이롭토시스
        if self.caspase_1 > 0.8:
            self.is_alive = False
            self.death_cause = "Pyroptosis"
            return

        # 2. 페롭토시스
        if self.iron_concentration > 0.6 and self.lipid_peroxidation > 0.7:
            self.is_alive = False
            self.death_cause = "Ferroptosis"
            return

        # 3. 아폽토시스
        if self.caspase_3_9 > 0.8:
            self.is_alive = False
            self.death_cause = "Apoptosis"
            return

    def _record_state(self):
        """현재 상태를 히스토리에 기록"""
        self.history.append({
            'age': self.age,
            'stage': self.cell_cycle_stages[self.current_stage_idx],
            'autophagy_activity': round(self.autophagy_activity, 3),
            'caspase_3_9': round(self.caspase_3_9, 3),
            'caspase_1': round(self.caspase_1, 3),
            'lipid_peroxidation': round(self.lipid_peroxidation, 3),
            'is_alive': self.is_alive,
            'death_cause': self.death_cause
        })

    def step(self):
        """1 타임스텝(시간) 흐름 진행"""
        if not self.is_alive:
            return

        self.age += 1
        self.update_molecular_signals()
        self.evaluate_cell_fate()

        if not self.is_alive:
            self._record_state()
            return

        # 세포 사멸을 면했다면 세포주기 진행 시도
        if self.check_checkpoints():
            prev_stage = self.cell_cycle_stages[self.current_stage_idx]
            self.current_stage_idx = (self.current_stage_idx + 1) % 4
        
        self._record_state()

    def get_state(self):
        """현재 상태를 딕셔너리로 반환"""
        return {
            'age': self.age,
            'stage': self.cell_cycle_stages[self.current_stage_idx],
            'is_alive': self.is_alive,
            'death_cause': self.death_cause,
            'nutrient_level': round(self.nutrient_level, 3),
            'dna_damage': round(self.dna_damage, 3),
            'ros_level': round(self.ros_level, 3),
            'iron_concentration': round(self.iron_concentration, 3),
            'gpx4_activity': round(self.gpx4_activity, 3),
            'infection_signal': round(self.infection_signal, 3),
            'spindle_attachment': round(self.spindle_attachment, 3),
            'autophagy_activity': round(self.autophagy_activity, 3),
            'caspase_3_9': round(self.caspase_3_9, 3),
            'caspase_1': round(self.caspase_1, 3),
            'lipid_peroxidation': round(self.lipid_peroxidation, 3)
        }
    
    def reset(self):
        """셀을 초기 상태로 리셋"""
        self.__init__()
