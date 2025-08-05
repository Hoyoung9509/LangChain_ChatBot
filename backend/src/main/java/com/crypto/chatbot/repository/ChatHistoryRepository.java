package com.crypto.chatbot.repository;

import com.crypto.chatbot.entity.ChatHistory;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import org.springframework.stereotype.Repository;

import java.time.LocalDateTime;
import java.util.List;

@Repository
public interface ChatHistoryRepository extends JpaRepository<ChatHistory, Long> {
    
    /**
     * 세션 ID로 대화 기록 조회 (최신 순)
     */
    List<ChatHistory> findBySessionIdOrderByCreatedAtDesc(String sessionId);
    
    /**
     * 사용자 ID로 대화 기록 조회 (최신 순)
     */
    List<ChatHistory> findByUserIdOrderByCreatedAtDesc(String userId);
    
    /**
     * 특정 기간 내 대화 기록 조회
     */
    @Query("SELECT ch FROM ChatHistory ch WHERE ch.createdAt BETWEEN :startTime AND :endTime ORDER BY ch.createdAt DESC")
    List<ChatHistory> findByCreatedAtBetween(@Param("startTime") LocalDateTime startTime, 
                                           @Param("endTime") LocalDateTime endTime);
    
    /**
     * 최근 N개 대화 기록 조회
     */
    List<ChatHistory> findTop50ByOrderByCreatedAtDesc();
    
    /**
     * 세션별 대화 개수 조회
     */
    @Query("SELECT COUNT(ch) FROM ChatHistory ch WHERE ch.sessionId = :sessionId")
    Long countBySessionId(@Param("sessionId") String sessionId);
    
    /**
     * 사용자별 대화 개수 조회
     */
    @Query("SELECT COUNT(ch) FROM ChatHistory ch WHERE ch.userId = :userId")
    Long countByUserId(@Param("userId") String userId);
}