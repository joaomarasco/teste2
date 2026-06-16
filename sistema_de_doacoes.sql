-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Tempo de geração: 09/06/2026 às 02:53
-- Versão do servidor: 10.4.32-MariaDB
-- Versão do PHP: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Banco de dados: `sistema_de_doacoes`
--

-- --------------------------------------------------------

--
-- Estrutura para tabela `beneficiarios`
--

CREATE TABLE `beneficiarios` (
  `id_beneficiario` int(11) NOT NULL,
  `nome` varchar(100) NOT NULL,
  `email` varchar(100) DEFAULT NULL,
  `telefone` varchar(20) DEFAULT NULL,
  `endereco` varchar(200) DEFAULT NULL,
  `tipo_pessoa` varchar(2) NOT NULL,
  `renda_familiar` decimal(10,2) NOT NULL,
  `num_dependentes` int(11) NOT NULL,
  `vulnerabilidade` varchar(50) DEFAULT NULL,
  `cpf` varchar(14) DEFAULT NULL,
  `idade` int(11) DEFAULT NULL,
  `cnpj` varchar(18) DEFAULT NULL,
  `razao_social` varchar(100) DEFAULT NULL,
  `prioridade` int(11) DEFAULT 0,
  `data_cadastro` varchar(20) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estrutura para tabela `doacoes`
--

CREATE TABLE `doacoes` (
  `id_doacao` int(11) NOT NULL,
  `id_doador` int(11) NOT NULL,
  `cnpj_instituicao` varchar(18) NOT NULL,
  `id_beneficiario` int(11) DEFAULT NULL,
  `alimento` varchar(50) NOT NULL,
  `quantidade` int(11) NOT NULL,
  `data_doacao` varchar(20) DEFAULT NULL,
  `status` varchar(15) DEFAULT 'concluida'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estrutura para tabela `doadores`
--

CREATE TABLE `doadores` (
  `id_doador` int(11) NOT NULL,
  `nome` varchar(100) NOT NULL,
  `email` varchar(100) DEFAULT NULL,
  `telefone` varchar(20) DEFAULT NULL,
  `endereco` varchar(200) DEFAULT NULL,
  `tipo_pessoa` varchar(2) NOT NULL,
  `cpf` varchar(14) DEFAULT NULL,
  `cnpj` varchar(18) DEFAULT NULL,
  `razao_social` varchar(100) DEFAULT NULL,
  `data_cadastro` varchar(20) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Despejando dados para a tabela `doadores`
--

INSERT INTO `doadores` (`id_doador`, `nome`, `email`, `telefone`, `endereco`, `tipo_pessoa`, `cpf`, `cnpj`, `razao_social`, `data_cadastro`) VALUES
(1, 'João Marasco', 'jmarascodasilva@gmail.com', '6767676767', 'RUA SIX SEVEN 67', 'PF', '60086352059', NULL, NULL, '08/06/2026 21:29');

-- --------------------------------------------------------

--
-- Estrutura para tabela `estoques_instituicao`
--

CREATE TABLE `estoques_instituicao` (
  `cnpj_instituicao` varchar(18) NOT NULL,
  `alimento` varchar(50) NOT NULL,
  `quantidade` int(11) DEFAULT 0
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estrutura para tabela `instituicoes`
--

CREATE TABLE `instituicoes` (
  `cnpj` varchar(18) NOT NULL,
  `nome` varchar(100) NOT NULL,
  `email` varchar(100) DEFAULT NULL,
  `telefone` varchar(20) DEFAULT NULL,
  `endereco` varchar(200) DEFAULT NULL,
  `tipo` varchar(50) DEFAULT NULL,
  `data_cadastro` varchar(20) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estrutura para tabela `usuarios`
--

CREATE TABLE `usuarios` (
  `id_usuario` int(11) NOT NULL,
  `nome` varchar(100) NOT NULL,
  `email` varchar(120) NOT NULL,
  `senha_hash` varchar(255) NOT NULL,
  `perfil` varchar(10) NOT NULL DEFAULT 'comum',
  `data_cadastro` datetime DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Despejando dados para a tabela `usuarios`
--

INSERT INTO `usuarios` (`id_usuario`, `nome`, `email`, `senha_hash`, `perfil`, `data_cadastro`) VALUES
(1, 'Administrador', 'admin@sda.com', 'scrypt:32768:8:1$KU8EZf7yLi5mnyeO$1cf42560dfa9e09da9e7d78d184ed6a90d525918f8d1f938402d3f9f96e99a66f77cf88abf06179c8529c5da700b5ba27ba33d0d9c89ee71dc070e2d0bca915f', 'admin', '2026-06-08 21:28:54'),
(2, 'João Marasco', 'jmarascodasilva@gmail.com', 'scrypt:32768:8:1$8T1e6crVLx2ixnBu$925709e48a33be5ef164b7486983bbc3e71112bdfae755db3ae5534b2c7714fcb9bead22de56e1c5c017b402631be93481092a00af02fecd3b8157702e043bcd', 'comum', '2026-06-08 21:29:35');

--
-- Índices para tabelas despejadas
--

--
-- Índices de tabela `beneficiarios`
--
ALTER TABLE `beneficiarios`
  ADD PRIMARY KEY (`id_beneficiario`),
  ADD UNIQUE KEY `cpf` (`cpf`),
  ADD UNIQUE KEY `cnpj` (`cnpj`);

--
-- Índices de tabela `doacoes`
--
ALTER TABLE `doacoes`
  ADD PRIMARY KEY (`id_doacao`),
  ADD KEY `fk_doacao_doador` (`id_doador`),
  ADD KEY `fk_doacao_inst` (`cnpj_instituicao`);

--
-- Índices de tabela `doadores`
--
ALTER TABLE `doadores`
  ADD PRIMARY KEY (`id_doador`),
  ADD UNIQUE KEY `cpf` (`cpf`),
  ADD UNIQUE KEY `cnpj` (`cnpj`);

--
-- Índices de tabela `estoques_instituicao`
--
ALTER TABLE `estoques_instituicao`
  ADD PRIMARY KEY (`cnpj_instituicao`,`alimento`);

--
-- Índices de tabela `instituicoes`
--
ALTER TABLE `instituicoes`
  ADD PRIMARY KEY (`cnpj`);

--
-- Índices de tabela `usuarios`
--
ALTER TABLE `usuarios`
  ADD PRIMARY KEY (`id_usuario`),
  ADD UNIQUE KEY `email` (`email`);

--
-- AUTO_INCREMENT para tabelas despejadas
--

--
-- AUTO_INCREMENT de tabela `beneficiarios`
--
ALTER TABLE `beneficiarios`
  MODIFY `id_beneficiario` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de tabela `doacoes`
--
ALTER TABLE `doacoes`
  MODIFY `id_doacao` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de tabela `doadores`
--
ALTER TABLE `doadores`
  MODIFY `id_doador` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- AUTO_INCREMENT de tabela `usuarios`
--
ALTER TABLE `usuarios`
  MODIFY `id_usuario` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- Restrições para tabelas despejadas
--

--
-- Restrições para tabelas `doacoes`
--
ALTER TABLE `doacoes`
  ADD CONSTRAINT `fk_doacao_doador` FOREIGN KEY (`id_doador`) REFERENCES `doadores` (`id_doador`),
  ADD CONSTRAINT `fk_doacao_inst` FOREIGN KEY (`cnpj_instituicao`) REFERENCES `instituicoes` (`cnpj`);

--
-- Restrições para tabelas `estoques_instituicao`
--
ALTER TABLE `estoques_instituicao`
  ADD CONSTRAINT `fk_estoque_inst` FOREIGN KEY (`cnpj_instituicao`) REFERENCES `instituicoes` (`cnpj`) ON DELETE CASCADE;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
